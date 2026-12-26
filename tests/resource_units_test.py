"""Resource identities are independent of unit names and dimensions."""

import pytest

from energia import Currency, Model, Resource, Unit
from energia.modeling.parameters.conversion import Conversion
from energia.units import validate_resource_basis


@pytest.fixture
def model():
    model = Model()
    model.kg = Unit(label="kg")
    model.hydrogen, model.water = Resource(basis=model.kg), Resource(basis=model.kg)
    model.co2e, model.usd = Resource(basis=model.kg), Currency()
    return model


def test_common_units_do_not_authorize_substitution(model):
    validate_resource_basis(model.hydrogen, model.hydrogen)
    for target in (model.water, model.co2e, Resource(), model.usd, model.kg):
        with pytest.raises((TypeError, ValueError)):
            validate_resource_basis(model.hydrogen, target)
    with pytest.raises(ValueError):
        isolated = Resource()
        validate_resource_basis(isolated, isolated)


def test_only_declared_direction_and_valid_coefficients(model):
    source, target = model.water, model.hydrogen
    recipe = target - 9 * source
    validate_resource_basis(source, target, conversion=recipe)
    with pytest.raises(ValueError):
        validate_resource_basis(target, source, conversion=recipe)
    with pytest.raises(ValueError):
        validate_resource_basis(source, model.co2e, conversion=recipe)
    validate_resource_basis(
        source,
        target,
        conversion=Conversion.from_balance({source: [-9, -10], target: 1}),
    )
    for coefficient in (0, True, 1, float("-inf"), float("nan"), [], [-9, 0]):
        with pytest.raises(ValueError):
            validate_resource_basis(
                source,
                target,
                conversion=Conversion.from_balance({source: coefficient, target: 1}),
            )
    with pytest.raises(TypeError):
        validate_resource_basis(source, target, conversion=1)
    with pytest.raises(ValueError):
        validate_resource_basis(source, target, conversion=target - 2 * model.usd)


def test_resource_and_conversion_belong_to_one_model(model):
    foreign = Model()
    foreign.water, foreign.hydrogen, foreign.oxygen = Resource(), Resource(), Resource()
    for target, recipe in [
        (foreign.hydrogen, foreign.hydrogen - 9 * model.water),
        (model.hydrogen, foreign.hydrogen - 9 * foreign.water),
        (model.hydrogen, model.hydrogen - 9 * model.water + foreign.oxygen * 3),
    ]:
        with pytest.raises(ValueError):
            validate_resource_basis(model.water, target, conversion=recipe)


def test_singleton_yield_matches_conversion_broadcasting(model):
    recipe = Conversion.from_balance({model.water: [-9, -10], model.hydrogen: [1]})
    validate_resource_basis(model.water, model.hydrogen, conversion=recipe)
    assert recipe[model.hydrogen] == [1]
    mismatched = Conversion.from_balance(
        {model.water: [-9, -10], model.hydrogen: [1, 2, 3]}
    )
    with pytest.raises(ValueError):
        validate_resource_basis(model.water, model.hydrogen, conversion=mismatched)
