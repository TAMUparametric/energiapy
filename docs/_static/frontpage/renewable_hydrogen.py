# %% Define Flows
from energia import Currency, Model, Process, Resource

m = Model("renewable_hydrogen")
m.declare(Resource, [
    "sun", "wind", "power",
    "water", "hydrogen", "oxygen",
])

# %% Setup Processes
m.solar_farm = Process(
    m.power == -(1 / 0.75) * m.sun
)
m.wind_farm = Process(
    m.power == -(1 / 0.85) * m.wind
)
m.electrolyzer = Process(
    m.hydrogen == -(1 / 0.019) * m.power
    - (0.1753 / 0.019) * m.water
    + (0.7632 / 0.019) * m.oxygen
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
_ = m.sun.consume <= 100
_ = m.wind.consume <= 100
_ = m.oxygen.release >= 0

# %% Optimize!
m.cost = Currency()
_ = m.cost.spend(m.solar_farm.operate) == 567
_ = m.cost.spend(m.wind_farm.operate) == 990
_ = m.cost.spend(m.water.consume) == 0.001
m.cost.spend.opt()

total, = m.cost.spend.output(aslist=True)
print(f"Minimum cost = {total:,.2f}")
