"""Fix every optimal port decision in the original full-year equations."""

import argparse
import gzip
import json
import math
from pathlib import Path

from pyscipopt import Model


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--port", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", help="Run a single case in a separate process")
    parser.add_argument("--baseline-gwp", type=float, required=True)
    args = parser.parse_args()
    results = read(args.port)
    if args.case is None:
        import subprocess
        import sys

        checks = {}
        for label, case in results.items():
            if case["status"] != "optimal":
                continue
            record = args.work / f"crosscheck-{label}.json"
            subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--work",
                    str(args.work),
                    "--port",
                    str(args.port),
                    "--output",
                    str(record),
                    "--case",
                    label,
                    "--baseline-gwp",
                    str(args.baseline_gwp),
                ],
                check=True,
            )
            checks[label] = read(record)
            args.output.write_text(json.dumps(checks, indent=2) + "\n")
        return
    labels = read(args.work / "baseline-labels.json")
    model = Model()
    model.setIntParam("misc/usesymmetry", 0)
    model.setRealParam("limits/gap", 0.0)
    model.readProblem(str(args.work / "baseline.mps"))
    variables = {variable.name: variable for variable in model.getVars()}
    case = results[args.case]
    if args.case != "cost":
        model.addCons(
            variables[labels["emissions"]]
            <= args.baseline_gwp * (1 - int(args.case) / 100)
        )
    for field in ("production", "consumption", "discharge", "capacity", "materials"):
        for name, identifiers in labels[field].items():
            identifiers = (
                identifiers if isinstance(identifiers, list) else [identifiers]
            )
            values = case[field][name]
            values = values if isinstance(values, list) else [values]
            for identifier, value in zip(identifiers, values, strict=True):
                model.chgVarLb(variables[identifier], value)
                model.chgVarUb(variables[identifier], value)
    model.optimize()
    status = str(model.getStatus())
    if status != "optimal":
        raise RuntimeError(
            f"{args.case}: port decisions are not feasible in the original model: {status}"
        )
    objective = model.getObjVal()
    if not math.isclose(objective, case["objective"], rel_tol=1e-10, abs_tol=1e-5):
        raise RuntimeError(
            f"{args.case}: original objective differs for the fixed port decisions"
        )
    result = {
        "status": status,
        "original_objective": objective,
        "port_objective": case["objective"],
        "objective_abs_delta": abs(objective - case["objective"]),
        "checked": True,
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
