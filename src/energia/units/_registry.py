"""The physical vocabulary is shared. No model-specific state belongs here."""

from pint import UnitRegistry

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
kW = registry.kilowatt
MW = registry.megawatt
kWh = registry.kilowatt_hour
MWh = registry.megawatt_hour
K = registry.kelvin
degC = registry.degree_Celsius
delta_degC = registry.delta_degree_Celsius
