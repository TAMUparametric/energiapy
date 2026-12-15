"""Service and electricity purchases over the two-stage production schedule."""

from .application_notebooks import run_application


def test_renewable_supply_reduces_grid_purchases_with_limited_steel(tmp_path, monkeypatch):
    """Both schedules respect the orders and stock limit. Solar reduces grid use."""
    case = run_application("renewable_production", tmp_path, monkeypatch)
    monthly_demand = case["monthly_demand"]
    size = len(monthly_demand) * case["blocks_per_month"]
    for m, _ in case["cases"].values():
        sales = list(m.program.sales)
        sold = sum(m.program.sales.output(aslist=True))
        assert size == len(sales) and sold <= sum(monthly_demand) + 1e-6
        assert all(stock <= 800 + 1e-6 for stock in m.program.steel_inventory.output(aslist=True))

    grid_only = case["summary"]["Grid only"]
    with_renewables = case["summary"]["Grid and solar"]
    assert with_renewables["Total cost"] <= grid_only["Total cost"] + 1e-6
    assert with_renewables["Grid purchases"] < grid_only["Grid purchases"]
