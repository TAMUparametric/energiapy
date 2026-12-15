"""Exercise recovery of a custom indicator and rejection of a changed demand."""

from math import isclose

from .application_notebooks import run_application


def test_service_score_and_solution_files(tmp_path, monkeypatch):
    """The rebuilt model must recover both the indicator and the optimal cost."""
    case = run_application("../solution_workflow", tmp_path, monkeypatch)
    original, restored = case["original"], case["restored"]
    assert original.utility in original.game.players
    for model in (original, restored):
        assert isclose(model.service.release.output(aslist=True)[0], 6)
        assert isclose(model.reliability.service_score.output(aslist=True)[0], 12)
        assert isclose(model.program.active_objective.X, 18)

    assert case["record"]["format_version"] == 1
    assert isclose(case["record"]["objective_value"], 18)
    assert restored.program.solution.asdict() == original.program.solution.asdict()
    assert "fingerprint" in case["refusal"]
    assert not case["changed"].program.solutions
    assert case["changed"].program.active_objective.X is None

    case["write_files"](original, tmp_path)
    assert "ROWS" in (tmp_path / "formulation.mps").read_text(encoding="utf-8")
    assert (tmp_path / "result.energia").stat().st_size > 0
