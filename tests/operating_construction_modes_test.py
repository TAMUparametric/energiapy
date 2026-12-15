"""Check technology selection, hourly limits and the all-units price in the modes example."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_electrolyzer_modes_and_all_units_tariff(tmp_path, monkeypatch):
    """Only installed capacity may operate. A six-unit order reprices all six units."""
    case = run_application("../material_process_modes", tmp_path, monkeypatch)
    h2 = case["h2"]
    installed = case["installed"]
    assert isclose(sum(case["chosen"]), 1)
    assert np.allclose(installed, [0, 4])
    assert np.allclose(h2.power.consume(h2.hour).output(aslist=True), [80, 160, 120, 40])
    assert isclose(h2.steel.consume(h2.day).output(aslist=True)[0], 4)
    assert isclose(h2.membrane.consume(h2.day).output(aslist=True)[0], 2)
    assert isclose(h2.program.active_objective.X, 1240)

    for i, mode in enumerate(case["modes"]):
        hourly = h2.electrolyzer.operate(h2.hour, mode).output(aslist=True)
        assert max(hourly) <= installed[i] + 1e-7

    assert isclose(case["tariff"].program.active_objective.X, 48)
