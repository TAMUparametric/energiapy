"""Check each charge and balance for one representative hour."""

import pytest

from energia import Currency, Model, Periods, Process, Resource
from energia.units import MWh, kWh, per_unit_factor


def balance_rows(model):
    balances = []
    for resource in (model.power, model.product):
        row = getattr(model.program, f"{resource}_{model.network}_{model.hour}_grb")
        assert len(row) == 1
        assert sum(c is row for c in model.program.constraint_sets) == 1
        balances.append(row)
    return balances


@pytest.mark.parametrize("amount, basis", [(50, MWh), (0.05, kWh)])
@pytest.mark.parametrize("order", [("eur", "usd"), ("usd", "eur")])
@pytest.mark.parametrize("style", ["attributes", "declare"])
def test_hourly_charges_and_resource_balances(amount, basis, order, style):
    model = Model()
    model.hour = Periods()
    for name in order:
        setattr(model, name, Currency())

    price = amount * per_unit_factor(basis, kWh)
    if style == "attributes":
        model.set_default_currency(model.usd)
        model.power = Resource(take=True, price=price)
        model.product = Resource(demand=1)
        model.pem = Process(
            model.product == -55 * model.power, capacity=1, capex=10_000
        )
    else:
        model.declare(Resource, ["power", "product"])
        model.declare(Process, ["pem"])
        model.power.consume >= 0
        model.product.release == 1
        model.pem(model.product) == -55 * model.power
        model.pem.capacity == 1
        model.usd.spend(model.power.consume) == price
        model.usd.spend(model.pem.capacity) == 10_000
    model.network.locate(model.pem)
    model.usd.spend.obj()
    before = balance_rows(model)
    assert sum(map(len, model.program.constraint_sets)) == 10
    model.opt()
    assert model.program.status == "optimal"
    assert sum(map(len, model.program.constraint_sets)) == 10
    assert all(a is b for a, b in zip(before, balance_rows(model), strict=True))
    assert model.pem.capacity.output(aslist=True) == pytest.approx([1])
    assert model.product.release.output(aslist=True) == pytest.approx([1])
    assert model.power.consume.output(aslist=True) == pytest.approx([55])

    charges = model.spend.output(asdict=True)
    assert len(charges) == 3
    assert all(key[0] is model.usd.I for key in charges)
    power = model.usd.spend(model.power.consume)
    investment = model.usd.spend(model.pem.capacity)
    assert power.output(aslist=True) == pytest.approx([2.75])
    assert investment.output(aslist=True) == pytest.approx([10_000])
    assert model.program.obj() == pytest.approx(10_002.75)
