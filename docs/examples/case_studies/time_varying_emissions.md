# Time-varying emission factors in hydrogen production

This case study ports the public code accompanying Marco P. De Sousa, Rahul
Kakodkar, Betsie M. Flores, Saatvi Suresh, Harsh B. Shah, Dustin Kenefake,
Iosif Pappas, Xiao Fu, Doga C. Demirhan, Brianna Ruggiero, Mete Mutlu, and
Efstratios N. Pistikopoulos,
[*Integrating Time-Varying Environmental Indicators into an Energy Systems
Modeling and Optimization Framework for Enhanced Sustainability*](https://doi.org/10.69997/sct.171539)
(2025), to Energia 2.x. The original notebooks and their implemented assumptions
are the reference. The study retains the full 24-hour Houston input and the
240,000 kg daily hydrogen demand.

The constant and hourly notebooks are different comparators. In particular,
the hourly notebook adds ATR declarations, changes PEM capacity, and changes
some operating constraints. Differences in their results therefore cannot be
attributed solely to the choice of emission factors.

## Formulation and inputs

Hourly process activity converts resources using the original signed
coefficients. Purchases and discharges close every resource balance in every
hour. Daily hydrogen delivery is an equality; its hourly distribution remains
a decision. There is no storage in these two models.

For process activity $\mathbf{p}_{j,t}$, installed capacity
$\mathbf{k}_j$, conversion coefficient $\nu_{r,j}$, purchases
$\mathbf{c}_{r,t}$, and discharges $\mathbf{s}_{r,t}$, the balances are

$$
\sum_j \nu_{r,j}\mathbf{p}_{j,t}
+ \mathbf{c}_{r,t} - \mathbf{s}_{r,t}=0,
\qquad
\sum_t\mathbf{s}_{\mathrm{H_2},t}=240{,}000.
$$

Process bounds, purchase limits, ramp limits, and minimum SMR activity follow
each original scenario. The original profile normalization is retained: solar
and wind data are divided by their respective daily maxima before bounding
activity as a fraction of capacity. Electricity and gas prices, and the hourly
grid emission factors, recover their original magnitudes after normalization.

The constant grid coefficient is **353.83 kg CO2e/MWh**, as coded. It is not
replaced by the mean of the hourly series. Total GWP includes purchased natural
gas at **0.660979 kg CO2e/kg**, grid purchases, and the two explicitly discharged
CO2 streams. Captured CO2 has no emissions credit in the original model.

Costs are USD for this modeled day. Capital and fixed operating charges multiply
capacity; variable operating charges multiply hourly activity. The original
small capital coefficients and unit conventions are retained.

| Input | Treatment |
|---|---|
| `RT 20 AUGUST 2024.csv` | Exact original bytes, renamed locally; first 24 rows used |
| Day-ahead electricity and natural gas prices | Original hourly values |
| Solar and wind profiles | Original daily maximum normalization |
| Process and resource declarations | Effective original declarations, including name collision |
| Historic saved results | Never loaded; baseline rebuilt from original equations |

Download {download}`the executable model <time_varying_emissions.py>`,
{download}`the CSV <data/time_varying_emissions.csv>`, and
{download}`the coefficients <data/time_varying_emissions.json>`.
Keep the CSV and coefficients in a `data/` directory beside the Python file.
The model requires the declared Energia dependencies; HiGHS is the default.

## Run individual cases

From the directory containing the model:

```python
from time_varying_emissions import build

constant = build('constant').solve()
hourly = build('hourly').solve()
least_gwp = build('hourly', objective='emissions').solve()
constrained = build(
    'hourly', reduction=40, baseline_gwp=hourly['emissions'],
).solve()

print(hourly['cost'], hourly['emissions'])
print(hourly['production']['SMR'])  # all 24 hourly decisions
```

`build()` returns the inspectable Energia model and its decision samples.
`solve()` reports proven optimality or infeasibility, daily cost and GWP, process
capacities, and every hourly production, purchase, and discharge stream.
Other solver outcomes raise instead of being classified as infeasible.

## Reproduce all original scenarios

From the repository root:

```bash
python docs/examples/case_studies/time_varying_emissions.py --output /tmp/emission-factors.json
python docs/validation/time_varying_emissions/compare.py --port /tmp/emission-factors.json --output /tmp/emission-factors-parity.json
```

This runs **132 scenarios**: both cost/GWP extrema, the 14 manually specified
reduction cases in each notebook, and the hourly notebook's separate 1–100%
sweep. The sweep does not impose the manual cases' added ramp and SMR minimum
constraints. The two families are kept distinct. Infeasible scenarios remain
in the results with their solver status.

## Plot cost and emissions

![Original scenario families plotted separately](plots/time_varying_emissions.png)

The line shows the hourly notebook’s separate sweep. Markers show the manual
constant and hourly cases, which use different operating constraints.
Download the {download}`vector figure <plots/time_varying_emissions.svg>`.

The feasible sweep points can be plotted with Gana's default theme:

```python
import json
from gana.plotting import line

results = json.load(open('/tmp/emission-factors.json'))['scenarios']
points = [case for name, case in results.items()
          if name.startswith('hourly/sweep_') and case['status'] == 'optimal']
plot = line(
    [case['emissions'] / 1000 for case in points],
    x=[case['cost'] / 240_000 for case in points],
    label='Original hourly-factor sweep',
).with_options(xlabel='Hydrogen cost (USD/kg)', ylabel='Daily GWP (t CO2e)')
plot.show()
plot.save('emission-factors.pdf', profile='print', fig_size=(7.2, 3.8))
```

## Validation and source discrepancies

The comparison distinguishes numerical agreement with the original code from
agreement with the paper's reported results. Full scenario outcomes, tolerances,
source versions, and known discrepancies are documented below. These results
are a new baseline solve using the publicly available source; the original
publication's complete runtime environment and saved result files were not
provided.

```{toctree}
:maxdepth: 1

../../validation/time_varying_emissions/README
```
