# Checking the multi-location model

Compare two formulations of Rahul Kakodkar's `ml-sp-milp.ipynb` for Houston,
San Diego and New York. One problem minimizes the cost of meeting demand.
The other maximizes electricity delivered to New York. The
[source record](provenance.json) identifies the original notebook, annual
objectives, input files and their checksums.

## Start with 48 hours

From the repository root, use a shell with Python 3.12. Keep the output
outside `tools/multilocation_parity`. The commands below create a temporary
directory for the environment and results. Use the same shell for later steps.

```bash
work=$(mktemp -d)
python3.12 -m venv "$work/current"
"$work/current/bin/python" -m pip install -e . -r tools/multilocation_parity/current-requirements.txt
"$work/current/bin/python" -m tools.multilocation_parity "$work/short" --hours 48
```

The runner checks the four CSV files in [data](data/) against their recorded
hashes. It normalizes each series over the full year before selecting the
first 48 hours. You can choose any even number from 2 through 8,760.

Inspect `$work/short/results.json` for the objectives, residuals and
primal-dual gaps. The delivery problem minimizes negative delivery, so
reverse the sign of its objective to read the quantity delivered.
For each problem the output directory also contains two HiGHS logs, a
compressed hourly schedule and a table of installed capacities.

## What the comparison checks

- [Energia](energia_model.py) defines the resources, operations, capacities,
  storage and transport. The [assembly code](assembly.py) joins two-hour
  blocks into one linear program. Each block uses the same investment
  variables. Investment is charged once and all five inventories carry
  across block boundaries. All hours are solved together.
- The [second formulation](linear.py) builds the physical balances directly.
  HiGHS solves both formulations. The runner compares their objective values
  and checks the hourly Energia solution against the second set of equations.
  Multiple optimal schedules or zero-cost capacities can give the same result.
- The [regression tests](../../tests/multilocation_parity_test.py) compare
  the assembled formulation with a directly constructed Energia model.
  Both formulations use the same technology table and input data. Their
  agreement alone cannot detect an error in those shared inputs.

The tolerance is `1e-6` for feasibility and dual residuals and `0.001` for
objective differences and absolute primal-dual gaps. For the cost problem,
a feasible renewable design supplies an upper bound on expenditure.
The solver uses this bound to limit paid capacities and fixes free capacities
at their maxima. The final checks use the original unrestricted matrices.

## Input assumptions

| Quantity | Treatment |
| --- | --- |
| Inventory | Zero initially, with no required terminal level |
| Weather | 2019 direct normal irradiance and wind speed divided by their respective annual maxima at each site |
| Load | 2018 New York load scaled to an 80 MW peak |
| Gas price | Days 1–365 of 2020, with missing values filled and outliers replaced by neighboring values before scaling by the maximum. Each daily price applies for 24 hours. |
| Cost problem | New York releases at least the hourly demand. Houston and San Diego release no electricity. |
| Delivery problem | Maximize New York electricity release without the cost problem's demand requirement |
| Rail | Distances of 2,366 from Houston and 2,620 from San Diego, at 0.001667 per unit of flow per unit of distance |
| Electrolysis | One unit of electricity produces 0.019 units of hydrogen |
| Battery | Charge capacity costs 3,516,428 plus 87,910 per unit. Discharge and energy capacity have no capital charge. Inventory is limited to 10,000. |
| Carbon storage | At most 10,000 at each source site, with no discharge |

The original notebook declares a 3% rail loss but its balance equations
deliver the full amount shipped. This comparison follows those equations.
The representative-day example applies the loss explicitly. Its horizon
and transport assumptions differ from the annual study.

See [inputs.py](inputs.py) for the technology sets, conversion factors and
cost basis. Each process has one mode, zero minimum capacity and no binary
cost. Setting its availability indicator to one leaves the same feasible
choices for the continuous variables.

## Check the annual objectives

Only the complete 8,760-hour run checks the two annual objectives against
the source values. Allow several GB of memory and substantial solver time.
Omitting `--hours` selects the full year.

```bash
"$work/current/bin/python" -m tools.multilocation_parity "$work/annual"
```

To reuse solver bases, pass `--basis-dir` with a previous output directory.
The runner still solves and verifies each problem.

## Compare the short window with the historical implementation

The [workflow](../../.github/workflows/multilocation-parity.yml) runs the
48-hour comparison with a compatible historical Pyomo implementation.
The original study did not record its exact library commit. Use the pinned
version in a separate environment because later versions changed demand
handling. The historical and current runs must cover the same number of hours.

```bash
python3.12 -m venv "$work/legacy"
"$work/legacy/bin/python" -m pip install -r tools/multilocation_parity/legacy-requirements.txt
revision=c78c8902a7b45be4ed6d56a47341286271e855bf
digest=7eccb26670817b09eb9c88d8672c950a04bf447c29dbc78f4bbb1d47957636e4
curl -L --fail "https://codeload.github.com/TAMUparametric/energiapy/tar.gz/$revision" -o "$work/legacy.tar.gz"
printf '%s  %s\n' "$digest" "$work/legacy.tar.gz" | sha256sum --check &&
  mkdir "$work/source" &&
  tar -xzf "$work/legacy.tar.gz" -C "$work/source" --strip-components=1 &&
  PYTHONPATH="$work/source/src" "$work/legacy/bin/python" -m tools.multilocation_parity.legacy \
    "$work/historical" --hours 48 --compare "$work/short/results.json"
```

The historical runner writes `legacy.json` with absolute and scaled row
residuals. It compares both objectives to the current short run. The
workflow also offers a manual full-year run for the two current formulations.
