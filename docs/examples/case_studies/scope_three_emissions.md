# Hydrogen production with construction-material emissions

This case study ports the public annual implementation accompanying Marco P. De
Sousa, Betsie Sara Monserrat Montano Flores, Rahul Kakodkar and Efstratios N.
Pistikopoulos, [*Integrated optimization of hydrogen production: evaluating scope
3 emissions and sustainable pathways*](https://doi.org/10.1007/s10098-025-03274-x)
(Clean Technologies and Environmental Policy, 2025).

The reference is the executable notebook
[`Aiche_1_year_Design_and_Schedule.ipynb`](https://github.com/Marcopdsousa/Scope-3-Assessment/blob/7f3843b9150592f438edf484d49427b84f5856d5/Aiche_1_year_Design_and_Schedule.ipynb).
The port retains its complete 2023 input year, coefficients and original-code
assumptions. It is an implementation for comparison with that source; scientific
discrepancies are recorded in the [validation record](../../validation/scope_three_emissions/README.md).

## The annual problem

Nine processes serve hydrogen demand at a single location. They include grid,
solar and wind electricity, SMR, its separate capture process, PEM and alkaline
electrolysis, and two ATR declarations. The model contains 27 active resources
and 46 construction materials. Each of the 365 days must deliver at least
200,000 kg hydrogen. All 8,760 hours remain explicit.

For installed capacity $K_p$, hourly activity $q_{p,t}$, purchases $c_{r,t}$ and
releases $s_{r,t}$, the main physical restrictions are

$$
\sum_p \nu_{r,p}q_{p,t}+c_{r,t}-s_{r,t}=0,
\qquad
\sum_{t\in d}s_{\mathrm{H_2},t}\geq 200000.
$$

Each process is optional. Grid capacity, when selected, is $10^7$ MW; the solar
and wind contracts are 150 and 300 MW respectively. Other selected capacities
lie between 0.001 and $10^7$ in their declared process bases. Hourly output is
bounded by installed capacity and the original normalized renewable profiles.
SMR production is at least 30% of installed capacity and ramps by at most 5% of installed capacity per hour;
the corresponding ATR fractions are 20% and 10%. Ramps include midnight
transitions and do not wrap the last hour back to the first.

Construction stock is $M_m=\sum_p a_{m,p}K_p$. The original annual cost and GWP
expressions are

$$
C=\sum_p\left(\frac{c_p^{\mathrm{cap}}}{25}+c_p^{\mathrm{fix}}\right)K_p
+\sum_{p,t}c_p^{\mathrm{var}}q_{p,t}
+\sum_{r,t}\pi_{r,t}c_{r,t},
$$

$$
G=\sum_{r,t}\left(g_r^{\mathrm{buy}}c_{r,t}
+g_r^{\mathrm{release}}s_{r,t}\right)
+\frac{1}{25}\sum_m g_m M_m.
$$

Only capital cost and construction GWP receive the notebook's $1/25$ factor.
The study first minimizes cost, obtaining $G_0$, then minimizes the same cost
subject to $G\leq(1-\rho)G_0$ for the ten original reductions
$\rho=0.1,0.2,\ldots,1.0$. There is no storage in the executable source.

## Run and inspect

The complete coefficients and losslessly compressed effective profiles are
included. Running the case does not require Excel or the original repository.

```bash
python docs/examples/case_studies/scope_three_emissions.py --output /tmp/scope-three.json.gz
```

Use `--baseline-only` for the complete-year least-cost case. This is a large
annual MIP; it is not a short tutorial. Completed cases are checkpointed to the
output file. Every record includes hourly activity, purchases and releases,
installed capacities, material stocks, independently recalculated cost and GWP.

```python
from pathlib import Path
import runpy

case = runpy.run_path("docs/examples/case_studies/scope_three_emissions.py")
study = case["build"]()
result = study.solve()
print(result["cost"], result["emissions"])
print(result["material_emissions"])
```

The returned `study.model` is an Energia model. Resource purchases and releases,
process capacity/activity, and material use remain inspectable through their
ordinary Energia samples. The explicit daily demand and ramp constraints, cost
objective and carbon limit are registered in its Gana program.

## Verified full-year baseline

The least-cost port delivers an annual cost of **111,735,572.951210 USD** and
GWP of **940,464,990.907141 kg CO2e**. Its optimal objective differs from the
fresh original solve by less than 0.000002 USD. Independent physical residuals
are below 2.7e-10 in the original units.

Fixing these physical decisions in the original model also passes all
1,140,304 exported constraint rows and 920,909 column domains within the
unchanged 1e-5 comparison tolerance. The validation record explains numerical
refinement of derived accounting totals.

![Full-year baseline activity and construction GWP](plots/scope_three_baseline.png)

The upper panel summarizes all 8,760 solved hours as each day's mean and
within-day range. The lower panel shows annual construction GWP for the three
nonzero contributors. SMR's contribution is 1,663.98 kg CO2e/year and appears
small beside the solar and wind contracts. Download the
{download}`vector figure <plots/scope_three_baseline.svg>`.

Reproduce this figure from the frozen full-year decisions:

```bash
python docs/validation/scope_three_emissions/plot_results.py \
  --results docs/validation/scope_three_emissions/port.json.gz --baseline \
  --output /tmp/scope-three-baseline
```

**The ten reduction cases remain under validation.** The current frozen records
cover this complete-year baseline; they do not establish full-study parity.

## Original assumptions retained

The grid-price profile preserves the notebook's use of the *unfiltered* price
maximum as its nominal value. After outlier replacement and normalization, this
amplifies cleaned prices by approximately 8.48. Gas-price rows are repeated 30
times and truncated to 8,760 entries, as coded, rather than calendar aligned.
Neither is silently corrected.

The ATR balances produce internal coproducts without permitted discharge routes,
which prevents those processes from operating. Their coefficients and outlet
permissions are retained. Construction impacts for the solar/wind contracts also
remain, even though their capital costs are zero. Captured CO2 receives no
negative-emissions credit.

The implementation checks total GWP and construction-material contributions.
The notebook does not activate its available Scope 1/2 constraint families, so
this port does not claim a validated decomposition into all three emission
scopes. The paper's additional published scenarios are not automatically covered
by the eleven runs present in this public notebook.

The [validation record](../../validation/scope_three_emissions/README.md) gives
pinned sources, input hashes, environments, comparison scope and discrepancies.

```{toctree}
:maxdepth: 1

../../validation/scope_three_emissions/README
```
