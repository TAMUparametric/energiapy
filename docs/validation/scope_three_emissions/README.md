# Scope 3 hydrogen study: validation record

This is a full-year port of the public implementation accompanying [De Sousa
et al. (2025)](https://doi.org/10.1007/s10098-025-03274-x), *Integrated optimization
of hydrogen production: evaluating scope 3 emissions and sustainable pathways*.
Original authorship and formulation are retained.

## Pinned sources

| Component | Source |
|---|---|
| Study code and raw inputs | [Marcopdsousa/Scope-3-Assessment](https://github.com/Marcopdsousa/Scope-3-Assessment/tree/7f3843b9150592f438edf484d49427b84f5856d5), commit `7f3843b9150592f438edf484d49427b84f5856d5` |
| Notebook | `Aiche_1_year_Design_and_Schedule.ipynb`, SHA256 `58b0282e68442a1ea0b63ebeb54115cff323237ebc3364aae14bf956fd13f36c` |
| Compatible legacy framework | [Marcopdsousa/energiapy, Real-time](https://github.com/Marcopdsousa/energiapy/tree/be421a5fc3f3be363e181918d5455c227fc05749), commit `be421a5fc3f3be363e181918d5455c227fc05749` |
| Legacy Python source tree | SHA256 `f9403c77847aa4aad00d6e53f0cc9481d9f625b32172cccde46e8b7aa30a6fc8` over sorted relative `.py` paths followed by file bytes |
| Port base | `TAMUparametric/energiapy` commit `f288bd46a887cc21b36f9f9e8d21c37d00cff620`, Energia 2.3.0 |
| Effective hourly profiles | SHA256 `6235adec7696a89922c10ed1d36c90aa80f63a76dc1e5ce164edea0b14df88b9` for `scope_three_profiles.csv.gz` |

The compatible public framework is not a verified copy of the authors'
publication runtime. The baseline executes the pinned notebook's declarations
and model-building cells, changing input paths only. A cached temporal-tuple
lookup accelerates repeated index searches without changing tuple order or
model equations. Plotting, saved outputs and historical pickle files are not
executed or loaded.

The baseline contains 5,484,898 declared Pyomo variables and 1,140,304 constraints.
Only 920,909 variables are referenced in its LP export. The port preserves the
physical decisions and removes redundant auxiliary accounting equations and the
single material-mode binary duplicated for each process. It does not approximate
the hourly horizon. Native batches retain all 8,759 successive ramp intervals
per restricted process, including the 364 midnight transitions.

## Inputs and reproduction

The original active raw files are:

| File | SHA256 |
|---|---|
| `Historical Renewable availability/2023 Wind and Solar data.xlsx` | `ae95bcd32aba16360c47023c2d3e7a808de91aecfa2176263f3918dcf1bee253` |
| `Historical electricity prices/2023 Historical electricity prices.xlsx` | `b8486f13e368c811823e03dcb3c82c151ee2b077137489a4c790b64cff7eddda` |
| `Historical natural gas prices/Natural gas historical data.csv` | `f5ab25b606251caffe2d1de42b36a066887587c034eff120925eee30abe5f3ea` |

Other years in the public repository are not used by this notebook. Effective
8760-row profiles and all original process/material coefficients are included
with the example. To audit preprocessing from the unchanged raw files, install
`openpyxl` separately and run:

```bash
python docs/validation/scope_three_emissions/prepare_inputs.py \
  --source /path/to/Scope-3-Assessment --output /tmp/profiles.csv.gz
```

The recorded pandas 3.1.2 reproduction differs from the frozen pandas 2.3.3
profiles by at most `5.7e-14` in electricity price and zero in the other three
columns. Differences in floating reduction/CSV formatting can change the gzip
hash. The runtime checks the frozen file's exact hash; it uses its complete
original-environment values.

Use separate Python 3.12 environments. The baseline uses NumPy 1.26.4, pandas
2.3.3, Pyomo 6.11.0, highspy 1.16.1, and PySCIPOpt 6.3.0 (SCIP 10). The public
legacy package also imports matplotlib, scikit-learn, PPOPT and openpyxl.
The port uses the declared released dependencies Gana 1.6.0 and Vaelchi 0.1.1.
Package snapshots are included beside this record. Absolute editable-checkout
paths are omitted from those snapshots.

```bash
# Legacy environment, matching the pinned public framework and notebook:
python docs/validation/scope_three_emissions/legacy_export.py \
  --legacy-src /path/to/legacy-energiapy/src \
  --source /path/to/Scope-3-Assessment --output /tmp/scope-three-work
python docs/validation/scope_three_emissions/solve_legacy.py \
  --work /tmp/scope-three-work --output /tmp/scope-three-baseline.json.gz

# Energia 2.x environment:
python docs/examples/case_studies/scope_three_emissions.py \
  --output /tmp/scope-three-port.json.gz
python docs/validation/scope_three_emissions/compare.py \
  --baseline /tmp/scope-three-baseline.json.gz \
  --port /tmp/scope-three-port.json.gz --output /tmp/scope-three-parity.json
```

The original model is built and exported in one process, then solved in another
so Pyomo and the solver do not compete for memory. SCIP's exact presolve retains
a reconstruction map; HiGHS solves the presolved model at zero relative and
absolute MIP gap. Reconstructed values are checked against the original model.
This changes the solver handoff, not the source equations. The independent
initial SCIP baseline also agrees with the notebook's saved cost/GWP totals.
Saved notebook results are a cross-reference, not the parity baseline.

The ordinary example uses Energia's HiGHS entry point and verifies an actual
zero MIP gap, reoptimizing its retained formulation when needed. Verified
reoptimizations are loaded through Gana's fingerprint-checked JSON interface.
Previous solver instances are cleared before subsequent cases.

For a memory-efficient validation sweep, export the same full model once and
solve its exact MPS separately:

```bash
python docs/validation/scope_three_emissions/export_port.py --work /tmp/scope-three-work
python docs/validation/scope_three_emissions/solve_port.py \
  --work /tmp/scope-three-work --output /tmp/scope-three-port.json.gz
```

Both validation solvers use HiGHS 1.16.1 with one thread, disabled symmetry
and analytic-center heuristics, interior-point LP solves, and zero relative/
absolute MIP gaps. These options are described in the
[HiGHS reference](https://ergo-code.github.io/HiGHS/dev/options/definitions/). A partial design warm start does not fix any
final choice. HiGHS's exact presolve/postsolve maps return original-column values
before physical/accounting checks. The original framework's SCIP and HiGHS stages
run in separate processes, and SCIP reconstructs/checks original variables in a
third process. `--resume` retains completed sweep cases. These are numerical
solver settings and handoffs; they do not alter the scientific formulation.

## Checked scope and results

The complete-year least-cost case passes comparison. The fresh original solve
is optimal at `111735572.95121169 USD/year` and
`940464990.9071763 kg CO2e/year`. The port is optimal at
`111735572.95121002 USD/year` and `940464990.9071405 kg CO2e/year`:
objective difference `1.67e-6 USD/year`, GWP difference `3.58e-5 kg CO2e/year`,
and maximum independent physical residual `2.62e-10` in original units.

**Full-study validation is in progress.** The frozen records currently contain
that baseline case only. `parity.json` explicitly reports
`complete_case_set: false` and `passed: false` until all eleven cases are checked.
A passed baseline row is not a claim of complete study parity.

The port builds with 893,675 variables, 1,104,274 constraint rows and 365 daily
demand rows. Construction peak RSS is approximately 1.6 GB. All 239 regression
tests pass, including seven new checks; existing tests are unchanged. Coverage,
Ruff, types, complexity, fatal Flake8 and the warnings-as-errors documentation
build pass locally. Hosted checks remain separate evidence.

Two internal compiler adjustments preserve native resource-balance batches and
read bound metadata without materializing registered constraint rows. Scalar,
profile and symbolic lower-bound metadata retain their prior values/shapes.
The final metadata adjustment produces a byte-identical full MPS export;
`model-export-check.json` records both hashes. Public APIs, equations, solver
defaults and dependency requirements are unchanged.

The comparison requires the original least-cost run and all ten 10–100%
reductions. It checks solver outcomes, optimal cost, full stream names and
8760-value lengths, material quantities, daily demand, optional design bounds,
hourly capacity/profile limits, all resource balances, operating minima, ramps,
purchase limits, carbon caps, and independently recomputed cost/GWP. It records
per-stream differences because optimal dispatch and cost-free capacities can be
nonunique. No secondary objective is added to force matching decisions.

The full-year baseline's fixed decisions also pass the complete original MPS:
1,140,304 rows, 920,909 column bounds/domains and the original objective.
The maximum original-matrix residual is 6.80e-6, below the same 1e-5 gate.
`crosschecks.json` retains the result. Reproduce it in the legacy environment:

```bash
python docs/validation/scope_three_emissions/crosscheck.py \
  --work /tmp/scope-three-work --port /tmp/scope-three-port.json.gz \
  --baseline-gwp 940464990.9071763 --output /tmp/crosschecks.json
```

The original solver's presolve reconstruction leaves cancellation error in long
annual accounting sums. The checker reconstructs continuous auxiliary totals
using the unchanged original coefficients, protects every physical decision and
integer column, and evaluates every original row with compensated summation.
Four baseline auxiliaries change by at most 5.99e-5 in their original units;
annual GWP changes by -3.35e-5 kg CO2e. No coefficient, physical decision or
comparison tolerance is changed. The fixed-decision objective differs by
1.75e-6 USD/year. These are numerical accounting refinements, not a revised LCA
boundary or formulation.

Objective tolerances are `1e-8` relative or `1e-5` absolute; physical residuals
must remain below `1e-5` in original units. The result JSON is nonexecutable.
Parity with these public-code cases does not establish reproduction of every
published figure or scenario absent from the notebook.

## Discrepancy register

| ID | Original implementation | Port treatment |
|---|---|---|
| D01 | Cleaned electricity prices are normalized by their cleaned maximum but multiplied by the raw maximum, 4188.23 rather than 493.79. | Retain the effective price amplification. |
| D02 | Gas rows repeat 30 times, truncate to 8760, undergo 3-sigma masking/retained-mean fill, and are divided by 20. | Retain this preprocessing; do not calendar-align or reinterpret the unit factor. |
| D03 | ATR declarations produce internal coproducts without allowed discharge outlets. Their balances prevent operation. | Retain coefficients and outlet permissions; do not add sinks. |
| D04 | Grid/PV/wind capacities are optional fixed-size selections; other capacities are optional intervals. The single material-mode binary is linked to the process binary. | Preserve the projected design choices; omit the duplicate mode binary only. |
| D05 | Solar/wind PPA processes have zero capital cost but nonzero construction-material GWP. | Preserve both the cost and GWP coefficients. |
| D06 | Capital and material GWP are multiplied by 1/25; fixed/variable operation cost is not. | Apply precisely those factors, without adding a discounted annuity. |
| D07 | The source enables total GWP/material constraints, not the available Scope 1/2 families. | Report total GWP and construction contributions, without claiming validated scope decomposition. |
| D08 | Notebook introductory prose mentions multiple renewable and battery options; its executable model has nine processes and no storage. | Port the executable formulation; add no battery. |
| D09 | The paper discusses a minimum-GWP calculation/additional scenarios that are not separate runs in this public notebook. | Validate the eleven public-code cases; leave absent published runs explicitly unverified. |
| D10 | Natural-gas GWP is 0.960979, differing from the other paper's 0.660979. | Retain this paper's coefficient. |
| D11 | Captured CO2 has zero GWP and no disposal-cost/negative-credit extension. | Preserve the original accounting boundary. |

Scientific corrections belong in a separately identified extension after the
original implementation has been compared.
