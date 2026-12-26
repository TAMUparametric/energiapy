"""Convert entire profiles while keeping their original coordinates."""

import numpy as np
import pytest

from energia.units import K, MW, MWh, convert, degC, factor, h, kW


def test_bulk_conversion_preserves_input():
    values = np.linspace(0, 10, 100 * 8760).reshape(100, 8760)
    original = values.copy()
    converted = convert(values, MW, kW)
    assert values.shape == converted.shape
    np.testing.assert_array_equal(converted, original * factor(MW, kW))
    np.testing.assert_array_equal(values, original)
    np.testing.assert_allclose(convert(np.array([0, 25]), degC, K), [273.15, 298.15])


def test_labeled_energy_cost_requires_exact_hours_and_duration():
    xr = pytest.importorskip("xarray")
    pytest.importorskip("pint_xarray")
    power = xr.DataArray(
        [[10.0, 20.0], [20.0, 40.0]],
        dims=["site", "hour"],
        coords={"site": ["A", "B"], "hour": [0, 1]},
    )
    original = power.copy(deep=True)
    prices = xr.DataArray([50.0, 200.0], dims="hour", coords={"hour": [0, 1]})
    hours = xr.ones_like(prices)
    profile = convert(power, kW, MW)
    xr.testing.assert_identical(power, original)
    xr.testing.assert_allclose(profile, power / 1000)

    def cost(prices, hours):
        values, rates, durations = xr.align(profile, prices, hours, join="exact")
        energy = (values.pint.quantify(MW) * durations.pint.quantify(h)).pint.to(MWh)
        return (energy.pint.dequantify() * rates).sum("hour")

    total = cost(prices, hours)
    assert total.dims == ("site",)
    assert total.site.values.tolist() == ["A", "B"]
    np.testing.assert_allclose(total.values, [4.50, 9.00])
    with pytest.raises(ValueError):
        cost(prices.assign_coords(hour=[1, 2]), hours)
    with pytest.raises(ValueError):
        cost(prices, hours.assign_coords(hour=[0, 2]))
    with pytest.raises(ValueError):
        convert(power.assign_coords(hour=[1, 1]), kW, MW)
    with pytest.raises(TypeError):
        convert(power.pint.quantify(kW), kW, MW)
