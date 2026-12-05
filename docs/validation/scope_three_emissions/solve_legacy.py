"""Solve original annual equations with separate presolve, solver and postsolve processes.

SCIP retains exact original-variable reconstruction. HiGHS proves each presolved
MIP optimum at zero gap. Separating their lifetimes bounds peak memory without
reducing the study horizon, relaxing constraints or loading historical pickles.
"""

import argparse
import gzip
import json
import subprocess
import sys
from pathlib import Path


def write(path, result):
    """Write nonexecutable JSON, optionally compressed without a timestamp."""
    data = json.dumps(result).encode()
    path.write_bytes(gzip.compress(data, mtime=0) if path.suffix == ".gz" else data)


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def original(work, label, baseline):
    """Recreate the same deterministic SCIP transformation for either handoff."""
    from pyscipopt import Model

    model = Model()
    model.setIntParam("misc/usesymmetry", 0)
    model.setRealParam("limits/memory", 8000.0)
    model.readProblem(str(work / "baseline.mps"))
    labels = read(work / "baseline-labels.json")
    variables = {variable.name: variable for variable in model.getVars()}
    if label != "cost":
        model.addCons(
            variables[labels["emissions"]] <= baseline * (1 - int(label) / 100)
        )
    model.presolve()
    status = str(model.getStatus())
    if status not in ("unknown", "optimal", "infeasible"):
        raise RuntimeError(f"Original-model presolve was interrupted: {status}")
    return model, variables, labels


def stage(args):
    """Execute one memory-isolated stage for a complete annual case."""
    prefix = args.work / ("original-" + args.case)
    if args.stage == "presolve":
        model, _, _ = original(args.work, args.case, args.baseline_gwp)
        if str(model.getStatus()) == "infeasible":
            write(prefix.with_suffix(".status.json"), {"status": "infeasible"})
        else:
            model.writeProblem(str(prefix.with_suffix(".mps")), trans=True)
            write(prefix.with_suffix(".status.json"), {"status": "presolved"})
        return
    if args.stage == "solve":
        import highspy

        solver = highspy.Highs()
        solver.setOptionValue("threads", 1)
        solver.setOptionValue("mip_detect_symmetry", False)
        solver.setOptionValue("mip_rel_gap", 0.0)
        solver.setOptionValue("mip_abs_gap", 0.0)
        solver.readModel(str(prefix.with_suffix(".mps")))
        lp = solver.getLp()
        indices = [
            index
            for index, kind in enumerate(lp.integrality_)
            if kind != highspy.HighsVarType.kContinuous
        ]
        # Infeasible ATR selections have already been eliminated by presolve.
        # Hints are never fixed in the final MIP; integer implied capacities use
        # their actual upper bound, rather than being mistaken for binaries.
        from highs_compact import optimize

        status, proof = optimize(
            solver, {lp.col_names_[index]: lp.col_upper_[index] for index in indices}
        )
        result = {"status": status}
        if status == "optimal":
            result.update(
                values=dict(zip(lp.col_names_, solver.getSolution().col_value)),
                objective=solver.getObjectiveValue(),
                solver=proof,
            )
        elif status != "infeasible":
            raise RuntimeError(f"Original annual solve did not complete: {status}")
        write(prefix.with_suffix(".solution.json.gz"), result)
        return
    record = read(prefix.with_suffix(".solution.json.gz"))
    if record["status"] == "infeasible":
        write(prefix.with_suffix(".result.json.gz"), record)
        return
    model, variables, labels = original(args.work, args.case, args.baseline_gwp)
    solution = model.createSol()
    for variable in model.getVars(transformed=True):
        model.setSolVal(solution, variable, record["values"][variable.name])
    candidate = {
        name: float(model.getSolVal(solution, variable))
        for name, variable in variables.items()
    }

    def value(names):
        if isinstance(names, str):
            return candidate[names]
        if isinstance(names, list):
            return [value(name) for name in names]
        return {name: value(item) for name, item in names.items()}

    result = {name: value(item) for name, item in labels.items()}
    result["capacity"] = {name: [amount] for name, amount in result["capacity"].items()}
    result.update(
        status="optimal",
        objective=model.getSolObjVal(solution),
        original_feasible=True,
        solver=record["solver"],
    )
    model.freeSol(solution)
    variables.clear()
    model.freeProb()
    from crosscheck import verify_matrix

    cap = (
        args.baseline_gwp * (1 - int(args.case) / 100) if args.case != "cost" else None
    )
    result["original_matrix_check"] = verify_matrix(args.work, candidate, labels, cap)
    write(prefix.with_suffix(".result.json.gz"), result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--stage", choices=["presolve", "solve", "reconstruct"])
    parser.add_argument("--case")
    parser.add_argument("--baseline-gwp", type=float, default=0)
    args = parser.parse_args()
    if args.stage:
        stage(args)
        return
    if args.output is None:
        parser.error("--output is required for the complete suite")
    if not (args.work / "baseline.mps").exists():
        import highspy

        converter = highspy.Highs()
        converter.readModel(str(args.work / "baseline.lp"))
        converter.writeModel(str(args.work / "baseline.mps"))
        converter.clear()
        del converter
    results = read(args.output) if args.resume else {}
    for label in ["cost"] + [str(pct) for pct in range(10, 101, 10)]:
        if label in results:
            continue
        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--work",
            str(args.work),
            "--case",
            label,
            "--baseline-gwp",
            str(results.get("cost", {}).get("emissions", 0)),
        ]
        subprocess.run(command + ["--stage", "presolve"], check=True)
        prefix = args.work / ("original-" + label)
        if read(prefix.with_suffix(".status.json"))["status"] == "infeasible":
            result = {"status": "infeasible"}
        else:
            subprocess.run(command + ["--stage", "solve"], check=True)
            subprocess.run(command + ["--stage", "reconstruct"], check=True)
            result = read(prefix.with_suffix(".result.json.gz"))
        results[label] = result
        write(args.output, results)
        print("CASE", label, result["status"], result.get("objective"), flush=True)


if __name__ == "__main__":
    main()
