"""Rebuild original notebook scenarios in an isolated Energia 1.x environment.

Pass the pinned Real-time fork's src directory and the original notebook
repository. Only CSV path literals are changed. Historical pickle files and
notebook outputs are never loaded. HiGHS solves the original Pyomo equations.
"""

import argparse
import ast
import contextlib
import hashlib
import importlib.metadata
import io
import json
import sys
from pathlib import Path


class InputPath(ast.NodeTransformer):
    """Replace only the hard-coded location of the original input CSV."""

    def __init__(self, path):
        self.path = str(path)

    def visit_Constant(self, node):
        if isinstance(node.value, str) and node.value.endswith("RT 20 AUGUST 2024.csv"):
            node.value = self.path
        return node


def execute(source, namespace, path, assignments_only=False):
    tree = ast.parse(source)
    if assignments_only:
        tree.body = [node for node in tree.body if isinstance(node, ast.Assign)]
    exec(
        compile(InputPath(path).visit(tree), "<original notebook cell>", "exec"),
        namespace,
    )


def notebook_models(path, namespace, csv_path):
    """Yield cost, emission-minimum, and each explicitly constrained model."""
    cells = json.loads(path.read_text())["cells"]
    group = []
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        tree = ast.parse(source)
        constructors = [
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "formulate"
        ]
        if constructors:
            group = [source]
            model_name = constructors[0].targets[0].id
        elif group:
            solves = [
                node
                for node in tree.body
                if isinstance(node, ast.Assign)
                and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "solve"
            ]
            if solves:
                for code in group:
                    execute(code, namespace, csv_path)
                yield model_name, namespace[model_name]
                group = []
            else:
                group.append(source)
        elif "milp_cost" not in namespace:
            execute(source, namespace, csv_path, assignments_only=True)


def record(model, solver, pyo):
    # The notebook's unused dual-export suffix is unsupported for integer solves.
    if hasattr(model, "dual"):
        model.del_component(model.dual)
    result = solver.solve(model, load_solutions=False)
    status = str(result.solver.termination_condition)
    if status != "optimal":
        return {"status": status}
    model.solutions.load_from(result)
    objective = next(model.component_data_objects(pyo.Objective, active=True))

    def series(variable, names):
        return {
            name: [
                float(pyo.value(variable["HO", name, 0, hour])) for hour in range(24)
            ]
            for name in sorted(names)
        }

    cost = sum(
        pyo.value(getattr(model, name)[0])
        for name in (
            "Capex_network",
            "Fopex_network",
            "Vopex_network",
            "Incidental_network",
            "Inv_cost_network",
        )
    )
    cost += sum(pyo.value(model.B_network[name, 0]) for name in model.resources_purch)
    return {
        "status": status,
        "objective": float(pyo.value(objective)),
        "cost": float(cost),
        "emissions": float(pyo.value(model.global_warming_potential_network[0])),
        "capacity": {
            name: [float(pyo.value(model.Cap_P["HO", name, 0]))]
            for name in sorted(model.processes)
        },
        "production": series(model.P, model.processes),
        "consumption": series(model.C, model.resources_purch),
        "discharge": series(model.S, model.resources_sell),
        "rows": model.nconstraints(),
        "variables": model.nvariables(),
    }


def check_port(model, port, solver, pyo):
    """Fix common decisions to the port and solve the original auxiliary equations."""
    if port["status"] != "optimal":
        return {"status": port["status"], "checked": False}
    for field, variable in [
        ("production", model.P),
        ("consumption", model.C),
        ("discharge", model.S),
    ]:
        for name, values in port[field].items():
            for hour, value in enumerate(values):
                variable["HO", name, 0, hour].fix(value)
    for name, values in port["capacity"].items():
        model.Cap_P["HO", name, 0].fix(values[0])
    fixed = record(model, solver, pyo)
    return {
        "status": fixed["status"],
        "checked": True,
        "objective_abs_delta": abs(fixed["objective"] - port["objective"])
        if fixed["status"] == "optimal"
        else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-src", type=Path, required=True)
    parser.add_argument("--notebooks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--port",
        type=Path,
        help="Also verify port decisions in every optimal original model",
    )
    args = parser.parse_args()
    port = json.loads(args.port.read_text())["scenarios"] if args.port else None
    source_hash = hashlib.sha256()
    for source in sorted(args.legacy_src.rglob("*.py")):
        source_hash.update(str(source.relative_to(args.legacy_src)).encode())
        source_hash.update(source.read_bytes())
    if (
        source_hash.hexdigest()
        != "f9403c77847aa4aad00d6e53f0cc9481d9f625b32172cccde46e8b7aa30a6fc8"
    ):
        raise ValueError("Legacy source does not match the pinned Real-time fork")
    sys.path.insert(0, str(args.legacy_src.resolve()))
    import pandas as pd
    import pyomo.environ as pyo
    from energiapy.components.location import Location
    from energiapy.components.process import Process, VaryingProcess
    from energiapy.components.resource import Resource, Scope, VaryingResource
    from energiapy.components.scenario import Scenario
    from energiapy.components.temporal_scale import TemporalScale
    from energiapy.model.constraints.emission import (
        constraint_global_warming_potential_network_reduction,
    )
    from energiapy.model.formulate import Constraints, Objective, formulate

    csv_path = (
        Path(__file__).parents[2]
        / "examples/case_studies/data/time_varying_emissions.csv"
    )
    solver = pyo.SolverFactory("highs")
    solver.options["mip_rel_gap"] = 0.0
    solver.options["mip_abs_gap"] = 0.0
    output = {
        "environment": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "pandas", "pyomo", "highspy")
        },
        "python": sys.version,
        "scenarios": {},
        "inputs": {},
    }
    output["port_crosschecks"] = {}
    output["source"] = {
        "repository": "Marcopdsousa/energiapy",
        "commit": "be421a5fc3f3be363e181918d5455c227fc05749",
        "tree_sha256": source_hash.hexdigest(),
        "study_commit": "7bbf89ffcdbe3950dc3fd1e9ebce8122c9e6f2c4",
        "mip_rel_gap": 0,
        "mip_abs_gap": 0,
    }
    output["inputs"]["csv_sha256"] = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    for variant, filename in [
        ("constant", "Constant_EF.ipynb"),
        ("hourly", "Time_varying_EF.ipynb"),
    ]:
        path = args.notebooks / filename
        output["inputs"][filename] = hashlib.sha256(path.read_bytes()).hexdigest()
        expected_hash = {
            "constant": "d2be7e5e5e5749b5f19497f0ab6788ec1fe55becf75cf9636a98edceedcd3860",
            "hourly": "b94adb0dd3f444d5a40345684f185aeee8c51052677422872f249b8ccf310816",
        }[variant]
        if output["inputs"][filename] != expected_hash:
            raise ValueError("Notebook does not match the pinned publication code")
        namespace = locals().copy()
        namespace["ConstraintList"] = pyo.ConstraintList
        with contextlib.redirect_stdout(io.StringIO()):
            for name, model in notebook_models(path, namespace, csv_path):
                label = name.replace("milp_", "").replace("gwp_", "manual_")
                label = "emissions" if label == "gwp" else label
                item = record(model, solver, pyo)
                output["scenarios"][f"{variant}/{label}"] = item
                if port is not None:
                    output["port_crosschecks"][f"{variant}/{label}"] = check_port(
                        model, port[f"{variant}/{label}"], solver, pyo
                    )
                if name == "milp_cost":
                    baseline = item["emissions"]
                    # Later original cells expect this result dictionary.
                    namespace["results_cost"] = type(
                        "Baseline",
                        (),
                        {"output": {"global_warming_potential_network": {0: baseline}}},
                    )()
        if variant == "hourly":
            for pct in range(1, 101):
                with contextlib.redirect_stdout(io.StringIO()):
                    model = formulate(
                        scenario=namespace["scenario"],
                        constraints={
                            Constraints.COST,
                            Constraints.INVENTORY,
                            Constraints.PRODUCTION,
                            Constraints.RESOURCE_BALANCE,
                            Constraints.DEMAND,
                            Constraints.EMISSION,
                        },
                        objective=Objective.COST,
                        demand_sign="eq",
                    )
                    constraint_global_warming_potential_network_reduction(
                        model,
                        network_scale_level=0,
                        gwp_reduction_pct=pct,
                        gwp=baseline,
                    )
                    item = record(model, solver, pyo)
                output["scenarios"][f"{variant}/sweep_{pct}"] = item
                if port is not None:
                    output["port_crosschecks"][f"{variant}/sweep_{pct}"] = check_port(
                        model, port[f"{variant}/sweep_{pct}"], solver, pyo
                    )
        print(variant, "baseline scenarios recorded", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
