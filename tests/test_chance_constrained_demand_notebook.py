"""Check the solved marginal service levels and the costs of tighter targets."""

from .application_notebooks import run_application


def test_block_service_and_cost_across_targets(tmp_path, monkeypatch):
    comparison = run_application("chance_constrained_demand", tmp_path, monkeypatch)["comparison"]
    for probability, row in comparison.iterrows():
        assert row["Minimum block service probability"] >= probability - 1e-6
    assert comparison["Daily cost"].is_monotonic_increasing
