# Changelog

All notable changes to this project will be documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
with major releases reserved for fundamental changes to the modeling approach.

## [2.5.1] - 2027-01-01

### Added
- Support Gana 2.2 and 2.3 while keeping Gana 1.9.0 as the minimum.
  With Gana 2.3, use `as_gana` to convert bound samples and affine
  expressions without adding variables or constraints.
- Explore all five homepage graphs in place. Compare schedules and shipments,
  inspect the cost of reducing emissions and vary hydrogen demand and water
  availability on the patterned dispatch map. Open each notebook’s native
  Gana plot in the same example to inspect the underlying values.
- Compare the industrial energy hub at two natural gas prices with
  `tools/industrial_dispatch.py` when Gana provides interactive HTML export.
  Explore the saved comparison in the plotting tutorial or run the
  industrial notebook to compare your own schedules.
- Download the wheel and source archive from the GitHub release after
  publication to PyPI. Both files are checked against the PyPI hashes.

### Fixed
- Size unpriced plants from peak hourly activity in the mobility notebook's
  proposed design. Recheck the electricity and construction balances when
  importing the annual solution with Gana 2.1.1 and later.

## [2.5.0] - 2026-12-27

### Migration
- Rebuild and solve affected models, then recalculate reports. Check the
  currency of each charge, the direction of conversions and the number of
  constraints at each location. See the [measurement tutorial](https://energiapy.readthedocs.io/en/latest/tutorials/defining_components/measurement.html)
  for examples.

### Added
- `ExchangeRates` resolves complete sets of quotes by date and scenario.
  Static rates stay independent of the supplied observations.
- Check resource identity and conversion direction with
  `energia.units.validate_resource_basis`. The `labeled` extra adds xarray
  and pint-xarray for profiles with named coordinates.
- Use `energia.units` for physical conversions, including arrays, compound
  units, absolute temperatures and rates. Use `per_unit_factor(MWh, kWh)`
  to convert a price per MWh to a price per kWh.
- Choose `tonne` or `short_ton` explicitly. The existing `model.ton` stays
  metric. Model declarations now include `kWh`, `MWh` and `mile`.

### Changed
- Resolve physical units before binding prices or bounds and before
  scaling solver variables. Use `factor(MW, kW) * capacity` for a scale
  and `convert(value, degC, K)` for an absolute temperature. Energia
  rejects unit-bearing coefficients before registering a constraint.
- With multiple currencies, call `model.set_default_currency(model.usd)`
  before using implicit costs, or bind spend to a currency explicitly.
  This applies to `price`, `capex`, `opex`, `invcapex` and `inventory_cost`.
  Rebuild and solve models that relied on currency declaration order.
- Support Gana 2.1 alongside 1.9 and 2.0, with HiGHS still included.

### Fixed
- Commodity keys retain their identity in a balance. Resources from two
  models could previously combine into one coefficient when their names
  matched. Rebuild any affected recipes with resources from one model.
- A rejected duplicate currency stays unregistered. Dated quotes require
  registered currencies and rates that remain positive and finite as floats.
  Physical conversions reject nonfinite scalar results.
- Currency comparisons no longer declare parity. Call
  `model.eur.set_rate(model.usd, 1.0)` for equal values. The `exchange`
  mapping is read-only. Recalculate reports that used cross rates or
  currency comparisons, which could previously change a rate.
- Deriving a model unit leaves its parent intact. A root has no basis and
  has scale one. Recheck conversions that relied on reversed mass ratios.
  `source.howmany(target)` counts target units per source unit.
  One gram is 0.000001 metric tonnes.
- Model balances can be saved and restored on Python 3.15 without
  serializing Python bytecode.
- Addition and multiplication with numeric scalars work on either side of
  samples and combined expressions. Nonzero starts in `sum` are respected.
  Zero products preserve indexed constraint rows.
- Comparisons on expressions at different locations retain each constraint,
  even if the expressions have the same display name. Rebuild and solve
  affected models again. Earlier versions could silently omit equalities
  such as `5 + capacity == 8` or overwrite a previous constraint.

## [2.4.1] - 2026-12-23

### Changed
- Support Gana 1.9 and 2.0. For objectives declared through Energia,
  `model.program.obj()` returns the latest successful value in its declared
  sense. Use `model.program.obj(n_sol=0)` to read the first result.
- Gana 2.0 solution files preserve the declared objective and decision
  coordinate order. Rebuild the original model in the same order when
  importing a Gana 1.9 file.

### Fixed
- `Sample.bounds()` raises `RuntimeError` if either endpoint lacks a new
  optimal solution. A failed attempt leaves earlier results available.

## [2.4.0] - 2026-12-18

### Breaking changes
- Energia 2.4.0 requires `gana[highs]>=1.9.0,<2`. Upgrade with
  `python -m pip install --upgrade energiapy`. If you keep Energia 2.3.0,
  pin `gana==1.8.0`.
- Replace `fig.show()` with `fig.display()` for plots and grids.
  Mathematical `show()` is unchanged.
- Replace `row(a, b)` with `grid([a, b])` and `column(a, b)` with
  `grid([a], [b])`. For a list of rows, use `grid(*rows)`.
- `m.eval(*theta)` returns a mutable mapping keyed by the variables used
  in the solve. A same-named variable from another model raises `KeyError`.

### Added
- Support CPython 3.15 on Linux, Windows and Apple silicon. Intel Macs
  still require Python 3.12 or 3.13.
- Plot critical regions with `m.solution.plot()`. Use
  `point = m.solution.at(*theta)` to evaluate a point without recording it
  and inspect the equations in `point.region.equations`.

### Fixed
- Read the latest solution even when the model was inspected before solving.
- Component profiles accept `_nom` as an alias for `_nominal`. For example,
  `demand_nom=180` scales the demand profile to a peak of 180. If both
  spellings are supplied, `_nominal` takes precedence.
- Constraints on selected periods now bind the original operating and inventory
  variables. For example, `m.battery.inventory(m.hours[-1]) == 0` fixes only
  the final inventory. Slices across days use each day's capacity and preserve
  the requested order in results and plots.
- Large models keep resource balances and bound information in Gana's compact
  representation. Scalar, time-varying and symbolic bounds retain their values.
- The wheel installs Python modules only under `energia`, keeping the source
  directory's `__init__.py` out of the root of `site-packages`.

### Changed
- Energia uses `vaelchi>=0.3.0,<0.4` for normalization, DataFrame scaling and
  NSRDB access. Existing Energia imports still work. NSRDB loads `h5pyd` on
  demand and closes the remote file after reading.
- `energia.utils.math` still exports `find_euclidean_distance` and
  `generate_connectivity_matrix`. `energia.utils.data` still exports
  `remove_outliers`. All three now use `vaelchi.functions.legacy`.

### Documentation
- Five introductory notebooks build from a wind-powered factory to hydrogen
  production, solar power, storage and transport. A plotting tutorial follows
  a wind schedule from optimization to figure export.
- The new homepage and navigation separate tutorials, built models, case
  studies, publications and the API reference. Seventeen applications now
  explain the modeling steps alongside results and network diagrams.
- Three studies from published papers cover time-varying grid emissions,
  Scope 3 emissions in hydrogen production and the energy–materials–mobility
  nexus.

## [2.3.0] - 2026-11-22

### Added
- Samples, aspects and models return composable Gana plots for profiles, scatter,
  grouped/stacked bars, bands, intervals and areas. Select registered result
  domains without declaring variables or reapplying aggregation weights.
- Preserve complete time coordinates, sliced offsets, physical labels, declared
  units and explicit solution numbers. Reuse Gana's default theme, panel layouts
  and manuscript PDF/SVG/PNG export.
- All 12 case-study notebooks include interpreted result figures, with examples
  of dispatch, inventory, transport, cash flow, trade-offs and supplied intervals.

### Compatibility
- Supports Python 3.12, 3.13 and 3.14. Use Python 3.12 or 3.13 on Intel Macs
  while the Numba dependency lacks Python 3.14 binary wheels for that platform.
- Requires Gana 1.6.0 or newer within the 1.x series.
- `Sample.line()` and `Sample.bar()` now return plot descriptions. Call `show()`,
  `render()` or `save()` explicitly. Positional style arguments remain accepted.
  `Model.draw()` still displays immediately and preserves multiparametric dispatch.


### Changed
- `model.opt()`, `sample.opt()`, and combined sample objectives use HiGHS by default for deterministic LP and MILP models. Energia installs the solver through Gana. Pass `using="gurobi"` to select Gurobi.

## [2.2.0] - 2026-11-19

### Changed
- Clustering is maintained in Vaelchi. Energia depends on `vaelchi>=0.1.1,<0.2`
  and preserves `energia.surrogate.aggregation` and its `ahc` module as
  compatibility imports. New examples import from `vaelchi` directly.
- Documentation uses the new cubist logos and a light/dark theme switcher.
- getattr dunder to pull attrs from constituents in Storage
- AHC defaults to `selection="nearest_centroid"`, selecting one observed period
  per cluster and breaking ties with the earliest period. Pass `selection="legacy"`
  to reproduce historical representative selection. `AHCResult` records the
  chosen policy.

### Added
- `Sample.weighted_sum()` builds an explicit representative-period total for an
  objective or constraint using occurrence counts from Vaelchi or `Periods.weight`.
- `Model.save(as_type="json")` exports deterministic results in Gana's
  versioned JSON format. A rebuilt model can import a result after Gana
  verifies that its formulation matches the saved fingerprint.
- Standalone chronology-constrained AHC aggregation with representative profiles,
  labels, occurrence weights, reconstruction, and behavioral tests.

### Fixed
- The notebook exporter reports missing example notebooks before creating an
  output directory. Its dependencies are declared in the `docs` extra.
- Importing or reloading Energia respects the application's log level and
  handlers. Applications can enable progress messages through Python logging.
- `Model.save()` writes the latest or selected solver result atomically. It
  accepts an explicit destination and raises before writing if no result exists.
- A time scale inferred from a profile, or declared by dividing a coarser
  period, now creates a solver index for every subdivision. Time-sum
  constraints link the resulting decisions to their coarser totals.
- Each model copies its initializer list. Reusing a list across models now runs
  the default recipes and instructions only for models that request them, once per model.
- One-period process conversions accept a single coefficient in a list, such
  as `[-5]`, and expand scalar coefficients to the same length.
- Locating an operation applies its default capacity bound at the finest operating
  time scale introduced by the conversion. Explicit upper and equality bounds are
  preserved, and repeated placement keeps the same operating constraints.
- A process, transport, or storage can now be located before any operating activity
  is declared. The first operating bound uses the model horizon when no local
  operating time scale has been declared.
- Locating storage now recognizes upper and equality bounds on inventory capacity
  in the scenario at the selected location and horizon, including a bound of zero.
- Locating storage preserves an explicit upper bound or equality on inventory at
  the selected location and period. A lower bound alone still allows placement
  to apply the default inventory limit.
- `Sample` equality and hashing use the aspect and its selected domain. Samples
  at different times or locations keep separate dictionary entries, and selecting
  the same sample again retrieves its entry after binding.
- Normalization uses a common scale for interval endpoints and preserves a
  shared resource price interval passed to `prep()`. Constant series normalize
  to zero with min–max scaling. Max scaling keeps an all-zero series at zero.
- DataFrame scaling preserves the index and column labels for `minmax` and
  `standard`, handles zero maxima, and raises `ValueError` for an unknown method.
- Ordinary variable mappings use `Aspect.maps` and reporting variable mappings use
  `Aspect.maps_report`. Repeating a mapping preserves the constraint coefficients.
- The `price` instruction now handles a resource price interval through Gana 1.2.0. It calculates `spend` as resource price times `consume`. The tiny example evaluates `spend` across that interval and initializes the paper-sorting model independently.
- Process conversion balances use the appropriate time scale for each resource, including lagged outputs ([#330](https://github.com/TAMUparametric/energiapy/pull/330)).
- `Model.output()` displays solutions with Gana 1.1.0's output API ([#331](https://github.com/TAMUparametric/energiapy/pull/331)).
- Conversion arithmetic accumulates repeated commodities, preserves saved operands, and combines time-varying coefficients elementwise ([#332](https://github.com/TAMUparametric/energiapy/pull/332)).
- Repeated linkage-parent lookups no longer duplicate routes in spatial sums.
  This restores the Seattle-Topeka example's total cost to 153,675 instead of
  counting each route five times.
- Registered linkages appear as leaves under their containing location in
  `Location.tree` and `Space.tree`. `Location.all()` yields each route once.
- Register Markdown documents with the loaded `myst-nb` parser, fixing the
  Read the Docs error "Source parser for markdown not registered". Constrain
  Sphinx and the book theme to the tested compatible versions.
- retry to fix strange variable index bug when writing inventory bound
- AHC error reporting uses actual cluster centroids and accumulates squared
  errors across all parent groups. Both selection modes report centroid SSE
  (`inertia`) and selected-profile SSE (`reconstruction_error`); the historical
  final-parent-only, cluster-count-divided `wcss_sum` is not retained.



## [2.1.6] - 2025-11-17

### Changed 
- Read Me
- Using helper functions to simplify classes 


## [2.1.5] - 2025-11-12

### Changed 
- Arranged classes better

### Fixed 
- Fixed printing issue for calculations 


## [2.1.4] - 2025-11-4
### New 
- Better plotting

## [2.1.3] - 2025-11-3
### Changed 
- Made Conversion subtypes for clarity

### Fixed
- Reverse Spatial Mapping

### New 
- Multilocation examples and tests
- Supply chain examples in energia.library.examples

## [2.1.2] - 2025-11-1
### Changed
- Samples write Calculate Constraint Directly
- Constraints made functions of Aspect 
- Domain tree simplified
- Active representation returned form list

### Fixed
- Passing sample as indices
- Documentation import issue

### New 
- Scenario to collect parameter input

## [2.1.1] - 2025-10-29
### Changed 
- More descriptive logging, with inline time 
- Horizon determination and period, tree
- Mode nomenclature and birthing

### Fixed
- Placed checks to avoid repeated mode constraints 
- Automatic generation of temporal objects (Periods)

### New 
- Handling of time, allows for better mapping


## [2.1.0] - 2025-10-20
### Changed
- **kwargs for parameter input 
- Instruct for specialized parameters
- Allows aliasing aspects 

## [2.0.2] - 2025-10-20
### Changed
- Use logging instead of print
- X | None instead of Optional[X] 
