"""Fix port decisions in the original equations and check their full MPS matrix."""

import argparse
import gzip
import json
import math
from pathlib import Path

from pyscipopt import Model


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def verify_matrix(work, candidate, labels, cap=None):
    """Check all original rows/bounds using accurate sums for long annual rows.

    Reconstruct derived accounting totals when presolve leaves rounding error.
    Original coefficients, physical decisions and comparison tolerance stay fixed.
    """
    import highspy
    import numpy as np
    from scipy.sparse import csc_matrix, csr_matrix

    parser = highspy.Highs()
    parser.setOptionValue("output_flag", False)
    parser.readModel(str(work / "baseline.mps"))
    lp = parser.getLp()
    positions = {name: index for index, name in enumerate(lp.col_names_)}
    values = np.asarray([candidate[name] for name in lp.col_names_])
    raw = lp.a_matrix_
    constructor = (
        csc_matrix if raw.format_ == highspy.MatrixFormat.kColwise else csr_matrix
    )
    matrix = constructor(
        (raw.value_, raw.index_, raw.start_), shape=(lp.num_row_, lp.num_col_)
    ).tocsr()
    network_column = positions[labels["emissions"]]
    original_total = values[network_column]
    fixed = set()
    for field in ("production", "consumption", "discharge", "capacity", "materials"):
        for identifiers in labels[field].values():
            identifiers = (
                identifiers if isinstance(identifiers, list) else [identifiers]
            )
            fixed.update(positions[name] for name in identifiers)
    integers = [
        index
        for index, kind in enumerate(lp.integrality_)
        if kind != highspy.HighsVarType.kContinuous
    ]
    protected = fixed | set(integers)
    lower, upper = np.asarray(lp.row_lower_), np.asarray(lp.row_upper_)
    corrections = []
    for _ in range(8):
        activity = matrix @ values
        error = np.maximum.reduce(
            [np.zeros(lp.num_row_), lower - activity, activity - upper]
        )
        # Sparse BLAS accumulation loses low bits in large annual sums.
        for index in np.flatnonzero(error > 1e-7):
            row = matrix.getrow(index)
            total = math.fsum(
                float(a) * values[j] for j, a in zip(row.indices, row.data)
            )
            error[index] = max(0, lower[index] - total, total - upper[index])
        bad = np.flatnonzero(error > 1e-5)
        if not len(bad):
            break
        changed = False
        for index in bad:
            if lower[index] != upper[index]:
                continue
            row = matrix.getrow(index)
            # Accounting definitions have one unit-coefficient total. Refine
            # only that continuous auxiliary, preserving every physical value.
            for sign in (1, -1):
                targets = [
                    j
                    for j, a in zip(row.indices, row.data)
                    if a == sign and j not in protected
                ]
                if len(targets) != 1:
                    continue
                column = targets[0]
                rest = math.fsum(
                    float(a) * values[j]
                    for j, a in zip(row.indices, row.data)
                    if j != column
                )
                updated = (upper[index] - rest) / sign
                corrections.append(abs(updated - values[column]))
                values[column] = updated
                changed = True
                break
        if not changed:
            break
    bound_error = np.maximum.reduce(
        [
            np.zeros(lp.num_col_),
            np.asarray(lp.col_lower_) - values,
            values - np.asarray(lp.col_upper_),
        ]
    )
    integers = [
        index
        for index, kind in enumerate(lp.integrality_)
        if kind != highspy.HighsVarType.kContinuous
    ]
    integrality = (
        float(np.max(np.abs(values[integers] - np.rint(values[integers]))))
        if integers
        else 0.0
    )
    cap_error = max(0, values[network_column] - cap) if cap is not None else 0.0
    residual = float(max(error.max(), bound_error.max(), integrality, cap_error))
    if not np.isfinite(values).all() or residual > 1e-5:
        raise RuntimeError(f"Original MPS residual {residual} exceeds 1e-5")
    objective = (
        math.fsum(a * value for a, value in zip(lp.col_cost_, values)) + lp.offset_
    )
    return {
        "checked": True,
        "rows_checked": lp.num_row_,
        "columns_checked": lp.num_col_,
        "max_original_residual": residual,
        "original_objective": objective,
        "annual_accounting_refinement": float(values[network_column] - original_total),
        "auxiliary_refinements": len(corrections),
        "max_auxiliary_refinement": max(corrections, default=0),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--port", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", help="Run one case in a separate process")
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
    model.hideOutput()
    model.setIntParam("misc/usesymmetry", 0)
    model.setRealParam("limits/gap", 0.0)
    model.readProblem(str(args.work / "baseline.mps"))
    variables = {variable.name: variable for variable in model.getVars()}
    case = results[args.case]
    cap = (
        args.baseline_gwp * (1 - int(args.case) / 100) if args.case != "cost" else None
    )
    if cap is not None:
        model.addCons(variables[labels["emissions"]] <= cap)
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
    if str(model.getStatus()) != "optimal":
        raise RuntimeError(
            f"{args.case}: fixed port decisions could not solve the original model"
        )
    candidate = {name: model.getVal(variable) for name, variable in variables.items()}
    variables.clear()
    model.freeProb()
    result = verify_matrix(args.work, candidate, labels, cap)
    result["port_objective"] = case["objective"]
    result["objective_abs_delta"] = abs(
        result["original_objective"] - case["objective"]
    )
    if not math.isclose(
        result["original_objective"], case["objective"], rel_tol=1e-10, abs_tol=1e-5
    ):
        raise RuntimeError(f"{args.case}: the fixed-port original objective differs")
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
