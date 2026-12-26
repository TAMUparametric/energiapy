"""A charge is registered once, in the currency chosen when it is bound."""

import pytest

from energia import Currency, Model, Periods, Process, Resource, Storage
from energia.units import MWh, kWh, per_unit_factor


def two_currencies(eur_first=True):
    model = Model()
    model.hour = Periods()
    if eur_first:
        model.eur, model.usd = Currency(), Currency()
    else:
        model.usd, model.eur = Currency(), Currency()
    return model


def state(model):
    return (
        tuple(model.added),
        tuple(model.resources),
        tuple(model.operations),
        tuple(model.currencies),
        tuple(model.program.variable_sets),
        tuple(model.program.constraint_sets),
    )


@pytest.mark.parametrize(
    "attribute,kind",
    [
        ("price", Resource),
        ("capex", Process),
        ("opex", Process),
        ("invcapex", Storage),
        ("inventory_cost", Storage),
        ("charge_opex", Storage),
        ("discharge_capex", Storage),
    ],
)
def test_ambiguous_binding_cannot_register_partial_components(attribute, kind):
    model = two_currencies()
    kwargs = {attribute: 0.05}
    if kind is Resource:
        kwargs["take"] = True
    component = kind(**kwargs)
    before = state(model)
    with pytest.raises(ValueError, match=attribute + ".*set_default_currency"):
        model.example = component
    assert state(model) == before
    assert component.model is None and not component.name
    assert "example" not in vars(model)


def test_currency_selection_requires_local_registration():
    model = two_currencies()
    before = state(model)
    for currency in (two_currencies().usd, Currency(), "usd", Resource()):
        with pytest.raises((TypeError, ValueError)):
            model.set_default_currency(currency)
    assert state(model) == before
    model.set_default_currency(model.usd)
    assert model.money is model.usd
    assert state(model) == before


def test_all_monetary_instructions_use_the_same_selection():
    model = two_currencies()
    model.set_default_currency(model.usd)
    model.power = Resource(take=True, price=0.05)
    model.plant = Process(capex=10, opex=2)
    model.tank = Storage(invcapex=20, inventory_cost=4)
    for sample in [
        model.power.price,
        model.plant.capex,
        model.plant.opex,
        model.tank.stored.invcapex,
        model.tank.stored.inventory_cost,
    ]:
        assert sample.domain.primary is model.usd


def test_default_changes_only_affect_new_bindings():
    model = Model()
    model.first = Resource(take=True, price=2)
    assert model.currencies == [model.cash]
    model.second = Resource(take=True, price=3)
    model.eur = Currency()
    with pytest.raises(ValueError, match="price.*set_default_currency"):
        _ = model.first.price
    model.set_default_currency(model.eur)
    model.third = Resource(take=True, price=4)
    for resource in [model.first, model.second, model.third]:
        resource.release == 1
    (model.cash.spend + model.eur.spend).opt()
    assert model.cash.spend.output(aslist=True) == pytest.approx([5])
    assert model.eur.spend.output(aslist=True) == pytest.approx([4])


@pytest.mark.parametrize("eur_first", [True, False])
@pytest.mark.parametrize("explicit", [True, False])
def test_one_hour_cost_and_charge_identities(eur_first, explicit):
    model = two_currencies(eur_first)
    model.set_default_currency(model.eur if explicit else model.usd)
    price = 50 * per_unit_factor(MWh, kWh)
    if explicit:
        model.declare(Resource, ["power", "product"])
        model.declare(Process, ["pem"])
        model.power.consume >= 0
        model.product.release == 1
        model.pem(model.product) == -55 * model.power
        model.pem.capacity == 1
        model.usd.spend(model.power.consume) == price
        model.usd.spend(model.pem.capacity) == 10_000
    else:
        model.power = Resource(take=True, price=price)
        model.product = Resource(demand=1)
        model.pem = Process(
            model.product == -55 * model.power, capacity=1, capex=10_000
        )
    model.network.locate(model.pem)
    model.usd.spend.opt()
    assert model.program.status == "optimal"
    assert model.power.consume.output(aslist=True) == pytest.approx([55])
    assert model.product.release.output(aslist=True) == pytest.approx([1])
    assert model.pem.capacity.output(aslist=True) == pytest.approx([1])
    charges = model.spend.output(asdict=True)
    assert len(charges) == 3
    assert all(key[0] is model.usd.I for key in charges)
    assert model.usd.spend(model.power.consume).output(aslist=True) == pytest.approx(
        [2.75]
    )
    assert model.usd.spend(model.pem.capacity).output(aslist=True) == pytest.approx(
        [10000]
    )
    assert model.program.obj() == pytest.approx(10002.75)
