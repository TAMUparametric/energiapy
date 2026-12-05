"""Export the pinned original full-year Pyomo equations without solving in memory.

The two model-building cells are executed unchanged after verifying notebook
and framework hashes. Input path replacement and cached temporal lookups affect
file locations and construction speed only. No historical pickles are loaded.
"""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path


class InputPaths(ast.NodeTransformer):
    """Relocate the original Windows input files into a study checkout."""

    def __init__(self, source):
        self.source = source

    def visit_Constant(self, node):
        if isinstance(node.value, str) and "C:/Users/" in node.value:
            node.value = str(self.source / node.value.split("/AICHE/")[1])
        return node


class Coordinates(list):
    """Cache the index of unique original temporal tuples."""

    def __init__(self, items):
        super().__init__(items)
        self.positions = {value: index for index, value in enumerate(self)}

    def index(self, item, *args):
        return super().index(item, *args) if args else self.positions[item]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-src", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, required=True, help="Working directory for LP and labels"
    )
    args = parser.parse_args()
    notebook = args.source / "Aiche_1_year_Design_and_Schedule.ipynb"
    if (
        hashlib.sha256(notebook.read_bytes()).hexdigest()
        != "58b0282e68442a1ea0b63ebeb54115cff323237ebc3364aae14bf956fd13f36c"
    ):
        raise ValueError("Notebook differs from the pinned public code")
    digest = hashlib.sha256()
    for path in sorted(args.legacy_src.rglob("*.py")):
        digest.update(str(path.relative_to(args.legacy_src)).encode())
        digest.update(path.read_bytes())
    if (
        digest.hexdigest()
        != "f9403c77847aa4aad00d6e53f0cc9481d9f625b32172cccde46e8b7aa30a6fc8"
    ):
        raise ValueError("Framework differs from the pinned Real-time fork")
    sys.path.insert(0, str(args.legacy_src.resolve()))
    import numpy
    import pandas as pd
    from energiapy.components.location import Location
    from energiapy.components.material import Material
    from energiapy.components.process import Process, VaryingProcess
    from energiapy.components.resource import Resource, Scope, VaryingResource
    from energiapy.components.scenario import Scenario
    from energiapy.components.temporal_scale import TemporalScale
    from energiapy.model.formulate import Constraints, Objective, formulate
    from pyomo.environ import ConstraintList

    original_iterator = TemporalScale.scale_iter

    def cached_iterator(self, level=None, scale_level=None):
        key = level if level is not None else scale_level
        cache = self.__dict__.setdefault("_cached_tuples", {})
        if key not in cache:
            cache[key] = Coordinates(original_iterator(self, key))
        return cache[key]

    TemporalScale.scale_iter = cached_iterator
    namespace = locals().copy()
    cells = json.loads(notebook.read_text())["cells"]
    for index, cell in enumerate(cells[:59]):
        if cell["cell_type"] != "code" or (index >= 53 and index not in (53, 58)):
            continue
        tree = ast.parse("".join(cell["source"]))
        if index < 53:
            tree.body = [node for node in tree.body if isinstance(node, ast.Assign)]
        exec(
            compile(
                InputPaths(args.source.resolve()).visit(tree),
                f"original cell {index}",
                "exec",
            ),
            namespace,
        )
    model = namespace["milp_cost"]
    args.output.mkdir(parents=True, exist_ok=True)
    _, symbol_id = model.write(
        str(args.output / "baseline.lp"), io_options={"symbolic_solver_labels": False}
    )
    symbols = model.solutions.symbol_map[symbol_id].byObject

    def label(variable):
        return symbols[id(variable)]

    mapping = {}
    for field, variable, names in [
        ("production", model.P, model.processes),
        ("consumption", model.C, model.resources_purch),
        ("discharge", model.S, model.resources_sell),
    ]:
        mapping[field] = {
            name: [
                label(variable["HO", name, 0, day, hour])
                for day in range(365)
                for hour in range(24)
            ]
            for name in sorted(names)
        }
    mapping["capacity"] = {
        name: label(model.Cap_P["HO", name, 0]) for name in sorted(model.processes)
    }
    mapping["emissions"] = label(model.global_warming_potential_network[0])
    mapping["material_emissions"] = {
        name: label(model.global_warming_potential_material["HO", name, 0])
        for name in sorted(model.processes)
    }
    mapping["materials"] = {
        name: label(model.material_network[name, 0]) for name in sorted(model.materials)
    }
    (args.output / "baseline-labels.json").write_text(json.dumps(mapping))
    print(json.dumps({"variables": model.nvariables(), "rows": model.nconstraints()}))


if __name__ == "__main__":
    main()
