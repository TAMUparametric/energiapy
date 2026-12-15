"""Check deliveries and freight when the direct route to the market closes."""

from math import isclose

from .application_notebooks import run_application


def test_network_disruption(tmp_path, monkeypatch):
    """A two-period closure must preserve deliveries and increase the cost."""
    case = run_application("ivanov_network", tmp_path, monkeypatch)
    demand, results = case["demand"], case["results"]
    for label, m in case["cases"].items():
        delivered = m.finished.release(m.node_5, m.interval)
        assert isclose(sum(delivered.output(aslist=True)), sum(demand))
        assert m.program.active_objective.X > 0
        for actual, required in zip(delivered.output(aslist=True), demand, strict=True):
            assert isclose(actual, required)

        freight = sum(
            sum(flow.output(aslist=True)) for flow in case["flows"][label].values()
        )
        emergency = sum(m.backup.operate(m.node_5, m.interval).output(aslist=True))
        assert isclose(freight + 100 * emergency, results.loc[label, "Cost"])
        assert isclose(emergency, results.loc[label, "Emergency purchases"])

    closed = case["flows"]["Route 4 → 5 disrupted"][4, 5]
    assert all(isclose(amount, 0) for amount in closed.output(aslist=True)[1:3])
    assert results.loc["Route 4 → 5 disrupted", "Emergency purchases"] > 0
    assert (
        results.loc["Route 4 → 5 disrupted", "Cost"]
        > results.loc["Base network", "Cost"]
    )
