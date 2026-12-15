# %% Define Flows
from energia import Currency, Model, Process, Resource

# Electricity in MWh, water and gases in tonnes.
m = Model("renewable_hydrogen")
m.declare(Resource, [
    "sun", "wind", "power",
    "water", "hydrogen", "oxygen",
])

# %% Setup Processes
# Each farm draws on its available electricity.
m.solar_farm = Process(m.power == -m.sun)
m.wind_farm = Process(m.power == -m.wind)
m.electrolyzer = Process(
    m.hydrogen == -(1 / 0.019) * m.power
    - 9 * m.water + 8 * m.oxygen
)

# %% Connect Sites
for plant in (
    m.solar_farm, m.wind_farm, m.electrolyzer
):
    _ = plant.operate >= 0
    plant.locate()

# %% Set Targets
_ = m.hydrogen.release >= 2
_ = m.water.consume <= 22
_ = m.sun.consume <= 75
_ = m.wind.consume <= 85
_ = m.oxygen.release >= 0

# %% Optimize!
# Illustrative rates in currency units (CU).
m.cost = Currency()
_ = m.cost.spend(m.solar_farm.operate) == 567
_ = m.cost.spend(m.wind_farm.operate) == 990
_ = m.cost.spend(m.water.consume) == 0.001
m.cost.spend.opt()

total, = m.cost.spend.output(aslist=True)
print(f"Minimum cost = {total:,.2f} CU")
