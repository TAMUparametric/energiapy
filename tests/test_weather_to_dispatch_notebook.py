"""Check dispatch from known device output and from the optional weather adapters."""

from importlib.util import find_spec
from math import isclose

import numpy as np
import pytest

from energia.library import external

from .application_notebooks import run_application


def test_dispatch_from_controlled_device_outputs(tmp_path, monkeypatch):
    """A half-loaded turbine fleet gives 1.8 MW and leaves 2.2 MW for PV or grid."""

    def inverter(weather, coord):
        return [{12: 125, 15: 50}.get(hour, 0) for hour in weather.index.hour]

    monkeypatch.setattr(external, "pvlib", inverter)
    monkeypatch.setattr(external, "windpowerlib", lambda weather: [900_000] * 24)
    case = run_application("../weather_to_dispatch", tmp_path, monkeypatch)

    # The 2.5 MW of PV available at noon covers the gap. At 15:00 it gives 1 MW.
    purchases = np.full(24, 2.2)
    purchases[12] = 0
    purchases[15] = 1.2
    assert np.allclose(case["grid"].output(aslist=True), purchases)
    assert isclose(case["m"].program.active_objective.X, 4960, abs_tol=1e-6)


@pytest.mark.skipif(
    find_spec("pvlib") is None or find_spec("windpowerlib") is None,
    reason="The device models require the optional pvlib and windpowerlib packages",
)
def test_weather_adapters_and_hourly_balance(tmp_path, monkeypatch):
    """Check real device ratings, renewable limits, grid purchases and total cost."""
    case = run_application("../weather_to_dispatch", tmp_path, monkeypatch)
    assert case["ac_watts"] is not None and case["wind_watts"] is not None
    pv, wind = case["pv_factor"], case["wind_factor"]
    assert np.isfinite(pv).all() and np.isfinite(wind).all()
    assert np.all((pv >= 0) & (pv <= 1))
    assert np.all((wind >= 0) & (wind <= 1))
    assert np.allclose(250 * pv, case["pv_watts"])
    assert np.allclose(1_800_000 * wind, case["wind_watts"])

    energy = 5 * pv + 3.6 * wind
    expected_grid = np.maximum(0, 4 - energy)
    bought = case["grid"].output(aslist=True)
    assert np.allclose(bought, expected_grid)
    assert isclose(
        case["m"].program.active_objective.X, 100 * expected_grid.sum(), abs_tol=1e-6
    )
    solar = np.array(case["solar"].output(aslist=True))
    turbines = np.array(case["wind"].output(aslist=True))
    assert np.all(solar <= 5 * pv + 1e-7)
    assert np.all(turbines <= 3.6 * wind + 1e-7)
    assert np.allclose(solar + turbines + bought, [4] * 24)
