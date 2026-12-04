"""Compare the full port with fresh 1.x baseline JSON, including hourly residuals."""

import argparse
import gzip
import hashlib
import importlib.metadata
import json
import math
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).parent
EXAMPLE = HERE.parents[1] / "examples/case_studies/time_varying_emissions.py"


def read(path):
    if path.suffix == ".gz":
        return json.loads(gzip.decompress(path.read_bytes()))
    return json.loads(path.read_text())


def residuals(case, spec, frame, variant, label, baseline):
    """Check every resource balance, physical bound, demand, ramp and carbon cap."""
    errors = []
    for resource in spec["resources"]:
        for hour in range(24):
            flow = sum(
                p["conversion"].get(resource, 0) * case["production"][name][hour]
                for name, p in spec["processes"].items()
            )
            flow += case["consumption"].get(resource, [0] * 24)[hour]
            flow -= case["discharge"].get(resource, [0] * 24)[hour]
            errors.append(abs(flow))
    errors.append(abs(sum(case["discharge"]["Pure Hydrogen"]) - 240_000))
    for name, properties in spec["processes"].items():
        capacity = case["capacity"][name][0]
        optional = label.startswith("manual_")
        errors += [max(0, -capacity), max(0, capacity - properties["prod_max"])]
        if not optional or capacity > 1e-7:
            errors.append(max(0, properties["prod_min"] - capacity))
        profile = [1] * 24
        if name in ("PV", "WF"):
            series = frame["PVGRPP_HO" if name == "PV" else "WGRPP_HO"]
            profile = (series / series.max()).tolist()
        for hour, value in enumerate(case["production"][name]):
            errors += [max(0, -value), max(0, value - capacity * profile[hour])]
    for name, values in case["consumption"].items():
        errors.extend(
            max(0, value - spec["resources"][name]["cons_max"], -value)
            for value in values
        )
    for values in case["discharge"].values():
        errors.extend(max(0, -value) for value in values)
    if not label.startswith("sweep_"):
        manual = label.startswith("manual_")
        minimum = (
            5 if manual else (0 if variant == "hourly" and label == "cost" else 1000)
        )
        errors.extend(max(0, minimum - value) for value in case["production"]["SMR"])
        ramps = (
            {"PEM": (3, False), "SMR": (3, False), "SMRCCS": (3, False)}
            if manual
            else {"SMR": (5000, True)}
        )
        if variant == "hourly" and label == "cost":
            ramps.update(
                {
                    name: (8000, True)
                    for name in ("ATR_CCS_R", "ATR_CCS_OC", "ATR_CCS_R_OC")
                }
            )
        for name, (limit, symmetric) in ramps.items():
            values = case["production"][name]
            errors.extend(
                max(0, (abs(b - a) if symmetric else b - a) - limit)
                for a, b in zip(values, values[1:])
            )
    if "_" in label:
        pct = int(label.split("_")[1])
        errors.append(max(0, case["emissions"] - baseline * (1 - pct / 100)))
    return max(errors)


def compare(baseline, port):
    module = runpy.run_path(str(EXAMPLE))
    old, new = baseline["scenarios"], port["scenarios"]
    if old.keys() != new.keys():
        raise ValueError("The scenario sets differ")
    rows = []
    for name, expected in old.items():
        actual = new[name]
        row = {
            "scenario": name,
            "status": actual["status"],
            "status_equal": actual["status"] == expected["status"],
        }
        if expected["status"] == actual["status"] == "optimal":
            variant, label = name.split("/")
            frame, spec = module["inputs"](variant)
            row["objective_abs_delta"] = abs(
                actual["objective"] - expected["objective"]
            )
            row["objective_equal"] = math.isclose(
                actual["objective"], expected["objective"], rel_tol=1e-8, abs_tol=1e-5
            )
            for field in ("cost", "emissions"):
                row[field + "_abs_delta"] = abs(actual[field] - expected[field])
            for field in ("capacity", "production", "consumption", "discharge"):
                if actual[field].keys() != expected[field].keys():
                    raise ValueError(f"{name}: {field} names differ")
                if any(
                    len(v) != len(actual[field][n]) for n, v in expected[field].items()
                ):
                    raise ValueError(f"{name}: {field} time lengths differ")
                row[field + "_max_abs_delta"] = max(
                    abs(a - b)
                    for n, values in expected[field].items()
                    for a, b in zip(actual[field][n], values)
                )
            row["max_residual"] = residuals(
                actual, spec, frame, variant, label, old[f"{variant}/cost"]["emissions"]
            )
            row["feasible"] = row["max_residual"] <= 1e-5
            metric = "emissions" if label == "emissions" else "cost"
            row["accounting_equal"] = math.isclose(
                actual["objective"], actual[metric], rel_tol=1e-10, abs_tol=1e-6
            )
            row["passed"] = (
                row["objective_equal"] and row["feasible"] and row["accounting_equal"]
            )
        else:
            row["passed"] = row["status_equal"]
        rows.append(row)
    return {
        "passed": all(row["passed"] for row in rows),
        "scenario_count": len(rows),
        "optimal": sum(row["status"] == "optimal" for row in rows),
        "infeasible": sum(row["status"] == "infeasible" for row in rows),
        "tolerances": {
            "objective_relative": 1e-8,
            "objective_absolute": 1e-5,
            "physical_residual_absolute": 1e-5,
        },
        "scenarios": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=HERE / "baseline.json.gz")
    parser.add_argument("--port", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = compare(read(args.baseline), read(args.port))
    report["environment"] = {
        name: importlib.metadata.version(name)
        for name in ("energiapy", "gana", "vaelchi", "numpy", "pandas", "highspy")
    }
    report["python"] = sys.version
    report["model_source_sha256"] = hashlib.sha256(EXAMPLE.read_bytes()).hexdigest()
    report["baseline_source"] = read(args.baseline).get("source", {})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print({k: report[k] for k in ("passed", "scenario_count", "optimal", "infeasible")})
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
