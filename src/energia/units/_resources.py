"""Guard resource identity before converting numerical magnitudes."""

from __future__ import annotations

from math import isfinite
from numbers import Real

from ..components.commodities.resource import Resource
from ..modeling.parameters.conversion import Conversion


def _registered(resource, model) -> bool:
    return (
        isinstance(resource, Resource)
        and model is not None
        and resource.model is model
        and any(item is resource for item in model.resources)
    )


def _coefficients(value):
    values = value if isinstance(value, list) else [value]
    if not values or any(
        isinstance(v, bool) or not isinstance(v, Real) or not isfinite(v) or v == 0
        for v in values
    ):
        message = "A resource conversion requires finite, nonzero coefficients"
        raise ValueError(message)
    return values


def validate_resource_basis(
    source: Resource,
    target: Resource,
    *,
    conversion: Conversion | None = None,
) -> None:
    """
    Require the same registered resource or an explicit directed conversion.

    This check does not apply process yields. Use the conversion's coefficients
    separately, after choosing the relevant period and physical units.
    """
    if not isinstance(source, Resource) or not isinstance(target, Resource):
        message = "Both endpoints must be Energia resources"
        raise TypeError(message)
    model = source.model
    if not _registered(source, model) or not _registered(target, model):
        message = "Both resources must be registered on the same model"
        raise ValueError(message)
    if source is target:
        return
    if conversion is None:
        message = "Changing resources requires an explicit Energia conversion"
        raise ValueError(message)
    if not isinstance(conversion, Conversion):
        message = "Expected an Energia Conversion"
        raise TypeError(message)
    _validate_owner(model, conversion)
    _validate_balance(source, target, conversion)


def _validate_owner(model, conversion):
    """Check any declared basis and operation in addition to the balance terms."""
    if conversion.resource is not None and not _registered(conversion.resource, model):
        message = "The conversion basis must belong to the same model"
        raise ValueError(message)
    operation = conversion.operation
    if operation is not None and (
        operation.model is not model
        or not any(item is operation for item in model.operations)
    ):
        message = "The conversion operation must belong to the same model"
        raise ValueError(message)


def _validate_balance(source, target, conversion):
    consumed = produced = False
    lengths = set()
    for resource, value in conversion.balance.items():
        if not _registered(resource, source.model):
            message = "Every term must be a resource on the same model"
            raise ValueError(message)
        values = _coefficients(value)
        if isinstance(value, list):
            lengths.add(len(values))
        if resource is source:
            consumed = max(values) < 0
        if resource is target:
            produced = min(values) > 0
    if not (consumed and produced) or len(lengths - {1}) > 1:
        message = (
            "Conversion must consume the source and produce the target in every period"
        )
        raise ValueError(message)
