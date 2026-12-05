"""Compare all original annual cases and independently check the full decisions."""

import argparse
import gzip
import json
import math
import runpy
from pathlib import Path

import numpy as np

EXAMPLE = Path(__file__).parents[2] / "examples/case_studies/scope_three_emissions.py"


def read(path):
    return json.loads(
        gzip.decompress(path.read_bytes())
        if path.suffix == ".gz"
        else path.read_bytes()
    )


def residuals(case, spec, frame, label, baseline):
    """Evaluate all 8760 hours, 365 demands, material stocks, ramps and design bounds."""
    errors = {}

    def error(name, values):
        errors[name] = float(np.max(np.abs(values)))

    zero = np.zeros(8760)
    for name in spec["resources"]:
        balance = sum(
            properties["conversion"].get(name, 0)
            * np.asarray(case["production"][process])
            for process, properties in spec["processes"].items()
        )
        balance += np.asarray(case["consumption"].get(name, zero))
        balance -= np.asarray(case["discharge"].get(name, zero))
        error("balance/" + name, balance)
    demand = np.asarray(case["discharge"]["Pure Hydrogen"]).reshape(365, 24).sum(axis=1)
    error("daily_demand", np.maximum(200000 - demand, 0))
    for name, properties in spec["processes"].items():
        capacity = case["capacity"][name]
        capacity = capacity[0] if isinstance(capacity, list) else capacity
        # Optional capacities are either zero or inside the original interval.
        error(
            "capacity/" + name,
            min(
                abs(capacity),
                max(
                    0,
                    properties["prod_min"] - capacity,
                    capacity - properties["prod_max"],
                ),
            ),
        )
        operation = np.asarray(case["production"][name])
        profile = (
            frame["solar" if name == "PV" else "wind"].to_numpy()
            if name in ("PV", "WF")
            else 1
        )
        error(
            "operation/" + name,
            np.maximum.reduce(
                [np.zeros(8760), -operation, operation - capacity * profile]
            ),
        )
        if name in ("SMR", "ATR_CCS_R", "ATR_CCS_R_OC"):
            minimum, ramp = (0.3, 0.05) if name == "SMR" else (0.2, 0.1)
            error("minimum/" + name, np.maximum(minimum * capacity - operation, 0))
            error(
                "ramp/" + name,
                np.maximum(np.abs(np.diff(operation)) - ramp * capacity, 0),
            )
    for name, values in case["consumption"].items():
        values = np.asarray(values)
        error(
            "purchase/" + name,
            np.maximum.reduce(
                [np.zeros(8760), -values, values - spec["resources"][name]["cons_max"]]
            ),
        )
    for name, values in case["discharge"].items():
        error("discharge/" + name, np.maximum(-np.asarray(values), 0))
    for name in spec["materials"]:
        amount = sum(
            properties["materials"].get(name, 0)
            * (
                case["capacity"][process][0]
                if isinstance(case["capacity"][process], list)
                else case["capacity"][process]
            )
            for process, properties in spec["processes"].items()
        )
        error("material/" + name, case["materials"][name] - amount)
    if label != "cost":
        error(
            "carbon_cap", max(0, case["emissions"] - baseline * (1 - int(label) / 100))
        )
    return errors


def compare(old, new):
    module = runpy.run_path(str(EXAMPLE))
    frame, spec = module["inputs"]()
    expected = {"cost"} | {str(pct) for pct in range(10, 101, 10)}
    if old.keys() != new.keys():
        raise ValueError("Baseline and port have different scenario sets")
    rows = []
    for label, baseline in old.items():
        actual = new[label]
        row = {
            "scenario": label,
            "status": actual["status"],
            "passed": baseline["status"] == actual["status"],
        }
        if baseline["status"] == actual["status"] == "optimal":
            row["objective_abs_delta"] = abs(
                actual["objective"] - baseline["objective"]
            )
            row["objective_equal"] = math.isclose(
                actual["objective"], baseline["objective"], rel_tol=1e-8, abs_tol=1e-5
            )
            checked = residuals(actual, spec, frame, label, old["cost"]["emissions"])
            row["residuals"] = checked
            row["max_residual"] = max(checked.values())
            recalculated = module["accounting"](actual, spec, frame)
            row["cost_accounting_delta"] = abs(
                recalculated["cost"] - actual["objective"]
            )
            row["gwp_accounting_delta"] = abs(
                recalculated["emissions"] - actual["emissions"]
            )
            row["emissions_abs_delta"] = abs(
                actual["emissions"] - baseline["emissions"]
            )
            for field in (
                "production",
                "consumption",
                "discharge",
                "capacity",
                "materials",
            ):
                if baseline[field].keys() != actual[field].keys():
                    raise ValueError(f"{label}: {field} names differ")
                differences = {}
                for name, values in baseline[field].items():
                    left, right = (
                        np.atleast_1d(values),
                        np.atleast_1d(actual[field][name]),
                    )
                    if left.shape != right.shape or (
                        field in ("production", "consumption", "discharge")
                        and len(left) != 8760
                    ):
                        raise ValueError(
                            f"{label}: {field}/{name} does not cover the original year"
                        )
                    differences[name] = float(np.max(np.abs(left - right)))
                row[field + "_max_abs_deltas"] = differences
            row["passed"] = (
                row["objective_equal"]
                and row["max_residual"] <= 1e-5
                and math.isclose(
                    recalculated["cost"],
                    actual["objective"],
                    rel_tol=1e-10,
                    abs_tol=1e-5,
                )
                and row["gwp_accounting_delta"] <= 1e-5
            )
        rows.append(row)
    return {
        "passed": set(old) == expected and all(row["passed"] for row in rows),
        "complete_case_set": set(old) == expected,
        "scenario_count": len(rows),
        "hours_per_case": 8760,
        "tolerances": {
            "objective_relative": 1e-8,
            "objective_absolute": 1e-5,
            "physical_residual_absolute": 1e-5,
        },
        "scenarios": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--port", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(read(args.baseline), read(args.port))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps({key: value for key, value in result.items() if key != "scenarios"})
    )
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
