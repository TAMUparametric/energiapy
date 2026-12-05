"""Full-year hydrogen design with construction-material GWP, De Sousa et al. (2025).

The 8760-hour inputs, daily demand, optional technologies, material coefficients,
minimum operating fractions, and ramps follow the original Energia 1.x code.
"""

import argparse
import gzip
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from gana import P, inf, sigma

from energia import Material, Model, Periods, Process, Resource
from energia.modeling.parameters.conversion import Conversion

DATA = Path(__file__).parent / "data"
HOURS = 8760
DEMAND = 200_000
ANNUALIZATION = 1 / 25


def inputs():
    """Load the complete original-code profiles and effective declarations."""
    path = DATA / "scope_three_profiles.csv.gz"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "6235adec7696a89922c10ed1d36c90aa80f63a76dc1e5ce164edea0b14df88b9"
    ):
        raise ValueError("Original-code profile checksum changed")
    frame = pd.DataFrame(
        np.loadtxt(path, delimiter=",", skiprows=1),
        columns=["electricity", "gas", "solar", "wind"],
    )
    if frame.shape != (HOURS, 4) or not np.isfinite(frame.to_numpy()).all():
        raise ValueError("The study requires all 8760 finite hourly profile rows")
    return frame, json.loads((DATA / "scope_three_emissions.json").read_text())


def _total(sample, weights=None):
    """Reduce the declared sample coordinates, retaining hourly coefficient alignment."""
    v = sample.V()
    return sigma(v if weights is None else P(*v.index, _=weights) * v)


@dataclass
class Study:
    """The inspectable Energia model and its original-code accounting quantities."""

    model: Model
    frame: pd.DataFrame
    spec: dict
    capacity: dict
    production: dict
    consumption: dict
    discharge: dict
    materials: dict
    emissions: object

    def solve(self, reduction=None, baseline_gwp=None):
        """Solve the original cost objective, optionally imposing a GWP reduction.

        Reusing a study replaces its named carbon constraint and preserves the
        complete hourly model. Each result reads the latest solution explicitly.
        """
        if self.model.program.n_formulations:
            previous = self.model.program.formulations[
                self.model.program.n_formulations - 1
            ]
            previous.clear()
        if reduction is not None:
            if baseline_gwp is None or not 0 <= reduction <= 100:
                raise ValueError("A reduction in [0, 100] requires baseline_gwp")
            self.model.program.carbon_limit = self.emissions <= baseline_gwp * (
                1 - reduction / 100
            )
        else:
            self.model.program.carbon_limit = self.emissions >= 0
        self.model.opt()
        backend = self.model.program.formulations[self.model.program.n_formulations - 1]
        status = backend.modelStatusToString(backend.getModelStatus()).lower()
        if status == "infeasible":
            return {"status": status}
        if status != "optimal":
            raise RuntimeError(f"Solver did not prove optimality: {status}")
        if backend.getLp().integrality_ and backend.getInfo().mip_gap != 0:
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
        if backend.getLp().integrality_ and backend.getInfo().mip_gap != 0:
            raise RuntimeError("The annual comparison requires a proven zero MIP gap")

        def values(samples):
            return {
                name: sample.V().output(
                    n_sol=self.model.program.n_solutions - 1, aslist=True
                )
                for name, sample in samples.items()
            }

        result = {
            "status": status,
            "objective": float(self.model.program.active_objective.X),
            "solver": {
                "name": "HiGHS",
                "objective_bound": backend.getInfo().mip_dual_bound,
                "relative_gap": backend.getInfo().mip_gap,
            },
            "capacity": values(self.capacity),
            "production": values(self.production),
            "consumption": values(self.consumption),
            "discharge": values(self.discharge),
            "materials": {
                name: sample.V().output(
                    n_sol=self.model.program.n_solutions - 1, aslist=True
                )[0]
                for name, sample in self.materials.items()
            },
        }
        result.update(accounting(result, self.spec, self.frame))
        return result


def accounting(result, spec, frame):
    """Recalculate annual costs and GWP from decision values and source coefficients."""
    purchasing, operating_gwp = 0.0, 0.0
    for name, values in result["consumption"].items():
        properties = spec["resources"][name]
        price = (
            frame[{"GridPower": "electricity", "Natural Gas": "gas"}[name]].to_numpy()
            if name in ("GridPower", "Natural Gas")
            else properties["price"]
        )
        purchasing += float(np.sum(np.asarray(values) * price))
        operating_gwp += properties["gwp"] * sum(values)
    for name, values in result["discharge"].items():
        operating_gwp += spec["resources"][name]["gwp"] * sum(values)
    capex, fopex, vopex = 0.0, 0.0, 0.0
    material_emissions = {}
    for name, properties in spec["processes"].items():
        capacity = result["capacity"][name][0]
        capex += ANNUALIZATION * properties["capex"] * capacity
        fopex += properties["fopex"] * capacity
        vopex += properties["vopex"] * sum(result["production"][name])
        material_emissions[name] = (
            ANNUALIZATION
            * capacity
            * sum(
                spec["materials"][material]["gwp"] * amount
                for material, amount in properties["materials"].items()
            )
        )
    return {
        "cost": purchasing + capex + fopex + vopex,
        "cost_components": {
            "purchases": purchasing,
            "capex": capex,
            "fopex": fopex,
            "vopex": vopex,
        },
        "operating_emissions": operating_gwp,
        "material_emissions": material_emissions,
        "emissions": operating_gwp + sum(material_emissions.values()),
    }


def add_ramps(model, operation, capacity, name, rate):
    """Limit each consecutive hour, including midnight but excluding year wrap."""
    # Root selections pair equally sized rows in source order.
    before = tuple(operation.index[:-2])
    changes = {
        "within_day": operation(*before, model.day.i, model.hour.i[1:])
        - operation(*before, model.day.i, model.hour.i[:-1]),
        "midnight": operation(*before, model.day.i[1:], model.hour.i[0])
        - operation(*before, model.day.i[:-1], model.hour.i[-1]),
    }
    for boundary, change in changes.items():
        setattr(model.program, f"{name}_{boundary}_ramp_up", change <= rate * capacity)
        setattr(
            model.program, f"{name}_{boundary}_ramp_down", change >= -rate * capacity
        )


def build():
    """Build the original complete year: nine processes and 46 construction materials."""
    frame, spec = inputs()
    m = Model("scope_three_hydrogen")
    m.hour = Periods()
    m.day = 24 * m.hour
    m.year = 365 * m.day
    resources, consumption, discharge = {}, {}, {}
    cost, emissions = 0, 0
    for index, (name, properties) in enumerate(spec["resources"].items()):
        resource = Resource(label=name)
        setattr(m, f"resource_{index}", resource)
        resources[name] = resource
        if properties["cons_max"] > 0:
            sample = resource.consume(m.hour)
            _ = sample <= properties["cons_max"]
            consumption[name] = sample
            price = (
                frame[{"GridPower": "electricity", "Natural Gas": "gas"}[name]].tolist()
                if name in ("GridPower", "Natural Gas")
                else None
            )
            cost += (
                _total(sample, price)
                if price is not None
                else properties["price"] * _total(sample)
            )
            emissions += properties["gwp"] * _total(sample)
        if properties["sell"]:
            sample = resource.release(m.hour)
            _ = sample >= 0
            discharge[name] = sample
            emissions += properties["gwp"] * _total(sample)
    materials, purchases = {}, {}
    for name, properties in spec["materials"].items():
        material = Material(label=name)
        setattr(m, "material_" + name.lower(), material)
        materials[name] = material
        quantity = material.consume(m.year)
        _ = quantity >= 0
        purchases[name] = quantity
        emissions += ANNUALIZATION * properties["gwp"] * quantity.V()
    capacities, production = {}, {}
    for name, properties in spec["processes"].items():
        conversion = Conversion.from_balance(
            {resources[r]: value for r, value in properties["conversion"].items()}
        )
        process = Process(conversion, label=name)
        setattr(m, name.lower(), process)
        capacity = process.capacity(m.year)
        _ = capacity.x >= properties["prod_min"]
        _ = capacity.x <= properties["prod_max"]
        operation = process.operate(m.hour)
        if name in ("PV", "WF"):
            _ = (
                operation.prep(norm=False)
                <= frame["solar" if name == "PV" else "wind"].tolist()
            )
        else:
            _ = operation <= 1
        if name in ("SMR", "ATR_CCS_R", "ATR_CCS_R_OC"):
            _ = operation >= (0.3 if name == "SMR" else 0.2)
        for material, amount in properties["materials"].items():
            _ = materials[material].use(capacity) == amount
        process.locate()
        capacities[name], production[name] = capacity, operation
        cost += (
            ANNUALIZATION * properties["capex"] + properties["fopex"]
        ) * capacity.V()
        cost += properties["vopex"] * _total(operation)
    m.program.daily_demand = sigma(discharge["Pure Hydrogen"].V(), m.hour.i) >= DEMAND
    for name, rate in (("SMR", 0.05), ("ATR_CCS_R", 0.1), ("ATR_CCS_R_OC", 0.1)):
        operation = production[name].V()
        capacity = capacities[name].V()
        add_ramps(m, operation, capacity, name, rate)
    m.program.cost = inf(cost)
    return Study(
        m,
        frame,
        spec,
        capacities,
        production,
        consumption,
        discharge,
        purchases,
        emissions,
    )


def write_results(path, results):
    """Checkpoint completed full-year cases as nonexecutable JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(results).encode()
    path.write_bytes(gzip.compress(data, mtime=0) if path.suffix == ".gz" else data)


def run(output=None):
    """Run the original least-cost case and ten reductions on the complete year."""
    study = build()
    results = {"cost": study.solve()}
    if output is not None:
        write_results(output, results)
    base = results["cost"]["emissions"]
    for pct in range(10, 101, 10):
        results[str(pct)] = study.solve(reduction=pct, baseline_gwp=base)
        if output is not None:
            write_results(output, results)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    results = {"cost": build().solve()} if args.baseline_only else run(args.output)
    write_results(args.output, results)
