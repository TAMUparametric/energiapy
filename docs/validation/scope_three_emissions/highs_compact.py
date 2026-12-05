"""Optimize a presolved MIP and reconstruct every original HiGHS column."""

import highspy


def optimize(original, hints):
    """Keep MIP search on compact columns; preserve exact presolve/postsolve maps."""
    original.presolve()
    status = original.getModelPresolveStatus()
    if status == highspy.HighsPresolveStatus.kInfeasible:
        return "infeasible", None
    if status == highspy.HighsPresolveStatus.kReducedToEmpty:
        original.run()
        return original.modelStatusToString(original.getModelStatus()).lower(), {
            "name": "HiGHS",
            "relative_gap": 0.0,
            "objective_bound": original.getObjectiveValue(),
        }
    compact = highspy.Highs()
    compact.setOptionValue("threads", 1)
    compact.setOptionValue("mip_detect_symmetry", False)
    compact.setOptionValue("mip_find_analytic_centre", False)
    compact.setOptionValue("solver", "ipm")
    compact.setOptionValue("mip_lp_solver", "ipm")
    compact.setOptionValue("mip_rel_gap", 0.0)
    compact.setOptionValue("mip_abs_gap", 0.0)
    compact.passModel(original.getPresolvedLp())
    lp = compact.getLp()
    integer = any(kind != highspy.HighsVarType.kContinuous for kind in lp.integrality_)
    indices = [
        index
        for index, name in enumerate(lp.col_names_)
        if integer
        and name in hints
        and lp.integrality_[index] != highspy.HighsVarType.kContinuous
    ]
    if indices:
        compact.setSolution(
            len(indices), indices, [hints[lp.col_names_[index]] for index in indices]
        )
    compact.run()
    status = compact.modelStatusToString(compact.getModelStatus()).lower()
    proof = None
    if status == "optimal":
        if integer and compact.getInfo().mip_gap != 0:
            raise RuntimeError("The annual comparison requires a proven zero MIP gap")
        proof = {
            "name": "HiGHS",
            "relative_gap": compact.getInfo().mip_gap if integer else 0.0,
            "objective_bound": compact.getInfo().mip_dual_bound
            if integer
            else compact.getObjectiveValue(),
        }
        original.postsolve(compact.getSolution())
        if not original.getSolution().value_valid:
            raise RuntimeError("HiGHS could not reconstruct the original decisions")
    elif status != "infeasible":
        raise RuntimeError(f"The annual solve did not complete: {status}")
    compact.clear()
    return status, proof
