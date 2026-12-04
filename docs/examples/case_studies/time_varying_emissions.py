"""Full 24-hour De Sousa et al. (2025) study using the Energia 2.x API.

The published notebooks define different constant and hourly comparators.
Their implemented coefficients, normalized profiles, and scenario-specific
constraints are retained; see time_varying_emissions.md for discrepancies.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from gana import inf

from energia import Model, Periods, Process, Resource
from energia.modeling.parameters.conversion import Conversion

DATA = Path(__file__).parent / "data"
INPUT_SHA256 = "831c30af9a9ec5ddbf3aa135816cd15f1e7e365379e8d0366ed620c11aec30a5"
REDUCTIONS = (10, 20, 30, 40, 50, 60, 70, 75, 78, 79, 85, 80, 90, 92)


def inputs(variant):
    """Load the original CSV's first 24 rows and the effective process declarations."""
    if variant not in ("constant", "hourly"):
        raise ValueError("variant must be constant or hourly")
    path = DATA / "time_varying_emissions.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUT_SHA256:
        raise ValueError("The original input CSV checksum changed")
    frame = pd.read_csv(path).iloc[:24]
    return frame, json.loads((DATA / "time_varying_emissions.json").read_text())[
        variant
    ]


def _name(name):
    return re.sub(r"\W+", "_", name).strip("_").lower()


@dataclass
class Study:
    """A model and the samples needed for independent parity comparisons."""

    model: Model
    spec: dict
    frame: object
    capacity: dict
    production: dict
    consumption: dict
    discharge: dict
    cost: object
    emissions: object

    def solve(self, using="highs"):
        """Solve and return JSON-compatible daily totals and every hourly stream."""
        self.model.opt(using=using)

        def values(samples):
            return {
                name: sample.V().output(
                    n_sol=self.model.program.n_solutions - 1, aslist=True
                )
                for name, sample in samples.items()
            }

        backend = self.model.program.formulations[self.model.program.n_formulations - 1]
        if using == "highs":
            status = backend.modelStatusToString(backend.getModelStatus()).lower()
        else:
            status = {2: "optimal", 3: "infeasible"}.get(
                backend.Status, str(backend.Status)
            )
        if status == "infeasible":
            return {"status": status}
        if status != "optimal":
            raise RuntimeError(f"Solver did not prove optimality: {status}")
        if using == "highs" and backend.getLp().integrality_:
            # Default MIP gaps can hide the study's 0.0001 capital charges.
            # Reoptimize the retained formulation, then import its named result
            # through Gana's fingerprint-checked public solution interface.
            backend.setOptionValue("mip_rel_gap", 0.0)
            backend.setOptionValue("mip_abs_gap", 0.0)
            backend.run()
            if (
                backend.modelStatusToString(backend.getModelStatus()).lower()
                != "optimal"
            ):
                raise RuntimeError("Strict MIP verification did not prove optimality")
            with TemporaryDirectory() as directory:
                path = Path(directory) / "strict.json"
                self.model.program.export_solution(path)
                record = json.loads(path.read_text())
                record["values"] = dict(
                    zip(backend.getLp().col_names_, backend.getSolution().col_value)
                )
                record["objective_value"] = backend.getObjectiveValue()
                path.write_text(json.dumps(record))
                self.model.program.import_solution(path)
        result = {
            "status": "optimal",
            "objective": float(self.model.program.active_objective.X),
            "capacity": values(self.capacity),
            "production": values(self.production),
            "consumption": values(self.consumption),
            "discharge": values(self.discharge),
        }
        cost, emissions = 0, 0
        for name, quantities in result["consumption"].items():
            properties = self.spec["resources"][name]
            price = (
                self.frame[
                    {"GridPower": "DAM Houston", "Natural Gas": "NG_Price"}[name]
                ].tolist()
                if name in ("GridPower", "Natural Gas")
                else [properties["price"]] * 24
            )
            factor = (
                self.frame["GWP"].tolist()
                if name == "GridPower" and self.model.name.endswith("hourly")
                else [properties["gwp"]] * 24
            )
            cost += sum(p * v for p, v in zip(price, quantities))
            emissions += sum(p * v for p, v in zip(factor, quantities))
        for name, quantities in result["discharge"].items():
            emissions += self.spec["resources"][name]["gwp"] * sum(quantities)
        for name, properties in self.spec["processes"].items():
            cost += (properties["capex"] + properties["fopex"]) * result["capacity"][
                name
            ][0]
            cost += properties["vopex"] * sum(result["production"][name])
        result.update(cost=cost, emissions=emissions)
        return result


def build(
    variant="constant", objective="cost", reduction=None, baseline_gwp=None, sweep=False
):
    """Build one original scenario without solving it.

    ``reduction`` reproduces the manually specified epsilon cases. ``sweep``
    reproduces the hourly notebook's separate 1--100% sweep, which omits the
    manual cases' operating constraints. Bounds are kg CO2e per day; costs USD.
    """
    if objective not in ("cost", "emissions"):
        raise ValueError("objective must be cost or emissions")
    if reduction is not None and (baseline_gwp is None or not 0 <= reduction <= 100):
        raise ValueError("A reduction in [0, 100] requires baseline_gwp")
    frame, spec = inputs(variant)
    m = Model(f"emission_factors_{variant}")
    m.hour = Periods()
    m.day = 24 * m.hour
    resources = {}
    consumption, discharge = {}, {}
    cost, emissions = 0, 0
    for name, properties in spec["resources"].items():
        resource = Resource(label=name)
        setattr(m, "resource_" + _name(name), resource)
        resources[name] = resource
        if properties["cons_max"] > 0:
            sample = resource.consume(m.hour)
            _ = sample <= properties["cons_max"]
            consumption[name] = sample
            price = (
                frame[
                    {"GridPower": "DAM Houston", "Natural Gas": "NG_Price"}[name]
                ].tolist()
                if name in ("GridPower", "Natural Gas")
                else [properties["price"]] * 24
            )
            factor = (
                frame["GWP"].tolist()
                if name == "GridPower" and variant == "hourly"
                else [properties["gwp"]] * 24
            )
            cost += sum(p * v for p, v in zip(price, sample.V()))
            emissions += sum(p * v for p, v in zip(factor, sample.V()))
        if properties["sell"]:
            sample = resource.release(m.hour)
            _ = sample >= 0
            discharge[name] = sample
            emissions += properties["gwp"] * sum(sample.V())

    # The original demand is a daily equality; hourly deliveries are unconstrained.
    capacities, production = {}, {}
    for name, properties in spec["processes"].items():
        conversion = Conversion.from_balance(
            {resources[r]: v for r, v in properties["conversion"].items()}
        )
        process = Process(conversion, label=name)
        setattr(m, _name(name), process)
        capacity = process.capacity(m.day)
        bounds = capacity.x if reduction is not None and not sweep else capacity
        _ = bounds >= properties["prod_min"]
        _ = bounds <= properties["prod_max"]
        operation = process.operate(m.hour)
        if name in ("PV", "WF"):
            profile = frame["PVGRPP_HO" if name == "PV" else "WGRPP_HO"]
            # scale_changer in the 1.x source divides each profile by its maximum.
            _ = operation.prep(norm=False) <= (profile / profile.max()).tolist()
        else:
            _ = operation <= 1
        process.locate()
        capacities[name], production[name] = capacity, operation
        cost += (properties["capex"] + properties["fopex"]) * capacity.V()[0]
        cost += properties["vopex"] * sum(operation.V())

    m.program.daily_hydrogen_demand = sum(discharge["Pure Hydrogen"].V()) == 240_000
    _operating_constraints(m, production, variant, objective, reduction, sweep)
    m.program.study_cost = cost
    m.program.study_emissions = emissions
    if reduction is not None:
        m.program.emissions_limit = emissions <= baseline_gwp * (1 - reduction / 100)
    m.program.study_objective = inf(emissions if objective == "emissions" else cost)
    return Study(
        m, spec, frame, capacities, production, consumption, discharge, cost, emissions
    )


def _operating_constraints(m, production, variant, objective, reduction, sweep):
    """Retain the notebooks' distinct minimum-output and ramp constraints."""
    if sweep:
        return
    minimum = (
        5
        if reduction is not None
        else (0 if variant == "hourly" and objective == "cost" else 1000)
    )
    smr = production["SMR"].V()
    for hour in range(24):
        setattr(m.program, f"smr_minimum_{hour}", smr[hour] >= minimum)
    ramps = (
        {"PEM": (3, False), "SMR": (3, False), "SMRCCS": (3, False)}
        if reduction is not None
        else {"SMR": (5000, True)}
    )
    if variant == "hourly" and objective == "cost" and reduction is None:
        ramps.update(
            {name: (8000, True) for name in ("ATR_CCS_R", "ATR_CCS_OC", "ATR_CCS_R_OC")}
        )
    for name, (limit, symmetric) in ramps.items():
        operation = production[name].V()
        for hour in range(1, 24):
            change = operation[hour] - operation[hour - 1]
            setattr(m.program, f"{name}_ramp_up_{hour}", change <= limit)
            if symmetric:
                setattr(m.program, f"{name}_ramp_down_{hour}", change >= -limit)


def run(using="highs"):
    """Solve both original extrema, 28 manual cases, and the 100-point hourly sweep."""
    scenarios = {}
    for variant in ("constant", "hourly"):
        baseline = build(variant).solve(using)
        scenarios[f"{variant}/cost"] = baseline
        scenarios[f"{variant}/emissions"] = build(variant, objective="emissions").solve(
            using
        )
        for pct in REDUCTIONS:
            scenarios[f"{variant}/manual_{pct}"] = build(
                variant, reduction=pct, baseline_gwp=baseline["emissions"]
            ).solve(using)
        if variant == "hourly":
            for pct in range(1, 101):
                scenarios[f"{variant}/sweep_{pct}"] = build(
                    variant,
                    reduction=pct,
                    baseline_gwp=baseline["emissions"],
                    sweep=True,
                ).solve(using)
    return scenarios


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--solver", choices=("highs", "gurobi"), default="highs")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"scenarios": run(args.solver)}, indent=2) + "\n")
