"""The physical vocabulary is shared. No model-specific state belongs here."""

from pint import UnitRegistry
from pint.compat import upcast_type_map

from ..components.commodities import Currency, Emission, Land, Material, Resource
from ..modeling.indices.sample import FuncOfSamples, Sample
from ..modeling.parameters.conversion import Conversion

# Let Energia reject a left-hand unit before Pint can wrap a symbolic expression.
for _cls in (
    Sample,
    FuncOfSamples,
    Conversion,
    Currency,
    Emission,
    Land,
    Material,
    Resource,
):
    upcast_type_map[f"{_cls.__module__}.{_cls.__qualname__}"] = _cls

registry = UnitRegistry(force_ndarray_like=True)

g = registry.gram
kg = registry.kilogram
tonne = registry.metric_ton
short_ton = registry.short_ton
m = registry.meter
m3 = m**3
L = registry.liter
s = registry.second
h = registry.hour
J = registry.joule
kilowatt = registry.kilowatt
MW = registry.megawatt
kilowatt_hour = registry.kilowatt_hour
MWh = registry.megawatt_hour
K = registry.kelvin
degree_celsius = registry.degree_Celsius
delta_degree_celsius = registry.delta_degree_Celsius
