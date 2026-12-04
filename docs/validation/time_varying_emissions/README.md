# Time-varying emission factors: validation record

This record concerns the full public notebooks accompanying [De Sousa et al.
(2025)](https://doi.org/10.69997/sct.171539). The original authors' process data,
coefficients, and case definitions remain authoritative for this port.

## Pinned sources

| Component | Source |
|---|---|
| Study notebooks and CSV | [Marcopdsousa/Time-varying-Emission-Factor](https://github.com/Marcopdsousa/Time-varying-Emission-Factor/tree/7bbf89ffcdbe3950dc3fd1e9ebce8122c9e6f2c4), commit `7bbf89ffcdbe3950dc3fd1e9ebce8122c9e6f2c4` |
| Legacy framework | [Marcopdsousa/energiapy, Real-time](https://github.com/Marcopdsousa/energiapy/tree/be421a5fc3f3be363e181918d5455c227fc05749), commit `be421a5fc3f3be363e181918d5455c227fc05749` |
| Port base | TAMUparametric/energiapy `f288bd46a887cc21b36f9f9e8d21c37d00cff620`, Energia 2.3.0 |
| Input CSV SHA256 | `831c30af9a9ec5ddbf3aa135816cd15f1e7e365379e8d0366ed620c11aec30a5` |

The legacy fork supplies the notebooks' time-dependent GWP and Scope APIs.
It is a compatible public implementation, not a verified copy of the authors'
original publication runtime. The runner checks both notebook hashes and a
hash of the fork's Python source tree before executing model-building cells.
The only edits to those cells replace the Windows CSV path. Unused plotting,
Excel-export, and pickle-processing cells are not executed. Removing the unused
Pyomo dual-export suffix allows integer models to solve with HiGHS and does not
change their equations.

`baseline.json.gz` contains new, losslessly compressed JSON results from that
source. It contains no executable serialization. `parity.json` records the
comparison for every original scenario, including infeasible cases.

## Reproduction

Use separate Python 3.12 environments for the legacy package and Energia 2.x.
The recorded legacy numerical dependencies are NumPy 1.26.4, pandas 2.3.3,
Pyomo 6.11.0, and highspy 1.16.1. The source runner also imports matplotlib,
scikit-learn, and PPOPT through the legacy package. Exact environment package
lists are included beside this record for reconstruction.

Clone the two public repositories and check out the commits above, then run
with the legacy environment:

```bash
python docs/validation/time_varying_emissions/legacy.py \
  --legacy-src /path/to/legacy-energiapy/src \
  --notebooks /path/to/Time-varying-Emission-Factor \
  --output /tmp/emission-factors-baseline.json
```

With the installed Energia 2.x environment:

```bash
python docs/examples/case_studies/time_varying_emissions.py --output /tmp/emission-factors-port.json
python docs/validation/time_varying_emissions/compare.py \
  --baseline /tmp/emission-factors-baseline.json \
  --port /tmp/emission-factors-port.json \
  --output /tmp/emission-factors-parity.json
```

Both baseline and port use HiGHS. Integer verification uses zero relative and
absolute MIP gaps: the default gap can accept a $0.020625 extra capacity charge.
The port reoptimizes its retained solver formulation with those tighter settings
and reads the latest solution through Gana's versioned JSON import/export API.
The model equations and original scenario definitions are unchanged. Gurobi is
an optional entry point, but only HiGHS results are validated here.

## Checked scope

The `Published study parity` workflow reruns all scenarios on pull requests.
The ordinary test matrix also checks both extrema, selected reduction cases,
and infeasibility against the frozen baseline without editing existing tests.

The comparison covers 132 cases: two objectives and 14 manual reduction cases
for each comparator, plus the hourly notebook's 100-point sweep. It compares
solver outcomes and optimal objectives and checks the names and lengths of all
hourly production, purchase, and discharge streams. It independently evaluates
resource balances, demand, capacity and purchase limits, ramps, minimum SMR
activity, and reduction caps from the reported decisions.

Objective tolerances are `1e-8` relative or `1e-5` absolute. Physical residuals
must not exceed `1e-5` in the original units. Per-stream differences are reported
without being hidden behind aggregate totals. Cost is USD/day and GWP kg CO2e/day.

## Results

All **132 outcomes match**: 92 optimal and 40 infeasible scenarios. The largest
optimal-objective difference is **3.5e-10**, and the largest independently
checked physical residual is **1.9e-9** in the original units.

| Scenario | Cost (USD/day) | GWP (kg CO2e/day) |
|---|---:|---:|
| Constant factors, minimum cost | 418147.806042 | 2863734.108607 |
| Hourly factors, minimum cost | 417837.124239 | 2862145.196108 |
| Constant factors, minimum GWP | Nonunique secondary metric | 737083.964234 |
| Hourly factors, minimum GWP | Nonunique secondary metric | 728722.199234 |

All 92 optimal port decisions were also fixed in the original Pyomo models.
The original auxiliary equations remained feasible and their objectives matched
within `1e-5`; `crosschecks.json` records these checks. Reproduce them by adding
`--port /tmp/emission-factors-port.json` to the legacy runner command.

Three scenarios have different hourly production vectors: `constant/emissions`,
`hourly/sweep_72`, and `hourly/sweep_73`. Their GWP totals and optimal objectives
agree. Zero-cost capacities also differ in some cases, and costs are nonunique
under the emissions-only objective. Per-case differences remain in `parity.json`;
these are not claims of identical dispatch or unique designs.

`port.json.gz` retains all port decisions for independent inspection. The plot
on the example page is generated from these solutions with Gana's default theme.

## Discrepancy register

| ID | Original behavior | Port treatment |
|---|---|---|
| D01 | Constant and hourly models have different technology sets, PEM capacities, and base-case operating restrictions. | Preserve both comparators separately; no attribution of the full difference solely to emission factors. |
| D02 | `AWE = Process(name='PEM', ...)` collides with the earlier PEM declaration. Legacy name-based equality retains the earlier PEM in the process set. | Keep the effective nine-process hourly model, including the 0.001 PEM capacity. Preserve Saatvi Suresh's contribution in the source attribution. |
| D03 | Hourly ATR declarations produce several resources with no permitted discharge route. Their balances prevent those routes from operating. | Preserve all coefficients, resources, and discharge permissions; do not silently add outlets. |
| D04 | The constant grid factor is 353.83. Both notebooks slice the input to its first 24 rows before constructing their profiles. | Retain the coefficient and slicing; do not substitute a recomputed average or include the extra observation. |
| D05 | The separate 1–100% sweep omits the manual reduction cases' added operating restrictions. Manual ramp limits constrain increases only; extrema use symmetric SMR ramps. | Reproduce the two families separately, including their different constraints. |
| D06 | Manual reduction cases enable network binaries and permit optional capacities. The extrema and sweep use mandatory minimum capacities. | Preserve the distinction in both comparators. |
| D07 | Zero-cost capacities and emissions-only objectives leave some reported capacities, costs, or hourly dispatches nonunique. | Record vector differences and the residual checks. Do not add a secondary objective or claim identical schedules. |
| D08 | The notebooks enable total-GWP accounting; their available Scope 1/2 constraint families are not selected. | Reproduce total GWP. Do not invent a validated scope-wise decomposition. |
| D09 | The paper discusses marginal emission factors, but this implementation consumes the supplied hourly GWP column. | Retain that series and describe it as hourly grid factors; no new marginal-factor calculation. |

The baseline is agreement with executable public source. It does not establish
that every figure, rounded table entry, or scientific assumption in the paper
has been independently reproduced or endorsed. Corrections to scientific
assumptions belong in a separately identified extension.
