"""Solve the full exported Energia formulation with a partial binary warm start.

The warm start supplies design choices only. HiGHS must prove the unconstrained
MIP optimum at zero gap; the choices are never fixed for the optimization.
"""

import argparse
import gzip
import json
import runpy
from pathlib import Path

import highspy
from highs_compact import optimize

EXAMPLE = Path(__file__).parents[2] / "examples/case_studies/scope_three_emissions.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    module = runpy.run_path(str(EXAMPLE))
    frame, spec = module["inputs"]()
    labels = json.loads((args.work / "port-labels.json").read_text())
    solver = highspy.Highs()
    solver.setOptionValue("threads", 1)
    solver.setOptionValue("mip_detect_symmetry", False)
    solver.setOptionValue("mip_rel_gap", 0.0)
    solver.setOptionValue("mip_abs_gap", 0.0)
    solver.readModel(str(args.work / "port.mps"))
    positions = {name: index for index, name in enumerate(solver.getLp().col_names_)}
    coefficients = labels.pop("gwp")
    binaries = labels.pop("binaries")
    solver.addRow(
        -highspy.kHighsInf,
        highspy.kHighsInf,
        len(coefficients),
        [positions[name] for name in coefficients],
        list(coefficients.values()),
    )
    carbon_row = solver.getNumRow() - 1
    if args.resume:
        results = json.loads(
            gzip.decompress(args.output.read_bytes())
            if args.output.suffix == ".gz"
            else args.output.read_bytes()
        )
    else:
        results = {}
    for label in ["cost"] + [str(pct) for pct in range(10, 101, 10)]:
        if label in results:
            continue
        if label != "cost":
            solver.changeRowBounds(
                carbon_row,
                -highspy.kHighsInf,
                results["cost"]["emissions"] * (1 - int(label) / 100),
            )
        hints = {
            name: (0 if process.startswith("ATR") else 1)
            for process, name in binaries.items()
        }
        status, proof = optimize(solver, hints)
        if status == "optimal":
            values = solver.getSolution().col_value

            def read(names):
                if isinstance(names, list):
                    return [values[positions[name]] for name in names]
                return {name: read(value) for name, value in names.items()}

            result = {field: read(samples) for field, samples in labels.items()}
            result["materials"] = {
                name: amount[0] for name, amount in result["materials"].items()
            }
            result.update(
                status=status,
                objective=solver.getObjectiveValue(),
                solver=proof,
            )
            result.update(module["accounting"](result, spec, frame))
            from compare import residuals

            base = (
                results["cost"]["emissions"] if label != "cost" else result["emissions"]
            )
            errors = residuals(result, spec, frame, label, base)
            if max(errors.values()) > 1e-5:
                raise RuntimeError(
                    "The solved annual decisions fail physical verification"
                )
        elif status == "infeasible":
            result = {"status": status}
        else:
            raise RuntimeError(f"The full-year solve did not finish: {status}")
        results[label] = result
        module["write_results"](args.output, results)
        print("CASE", label, status, result.get("objective"), flush=True)


if __name__ == "__main__":
    main()
