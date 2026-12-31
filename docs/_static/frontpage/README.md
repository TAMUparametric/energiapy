# Interactive homepage graphs

Each homepage graph comes from a plot defined in an Energia case study. The
exporter runs the storage, industrial energy hub, regional hydrogen and
multiparametric hydrogen notebooks up to their plots in temporary directories.
For the mobility study it uses the full-precision frontier and plotting cells
saved in the notebook. It leaves all notebook files unchanged.

To regenerate the five offline views, install Energia with the documentation
dependencies and Gana 2.2.1, then run from the repository root.

```sh
MPLBACKEND=Agg python tools/interactive_homepage.py docs/_static/plots/homepage
python -m pytest tests/homepage_exports_test.py
```

The exporter sets the figure size, typography and legend placement and saves
each plot with `gana.plotting.interactive`. Sphinx extracts the SVG from each
HTML file without redrawing it. The same SVG is available in print and with
JavaScript disabled. Building the docs from saved files requires no solver run.

Hover or tap to explore the graphs in place. The homepage uses the exported
panel coordinates, archived case data and hydrogen balances to show the
additional readouts. **Inspect plot data** opens the original Gana viewer in
the same example. **Back to example** restores the compact view.

For the hydrogen map, the striped region uses solar alone and the dotted region
uses solar and wind. The two regions share the solar limit. The unfilled area
below the water requirement is infeasible for this model.

## Archived high-definition figures

These earlier static exports are retained for reproducibility. The homepage
uses the notebook exports described above.

The storage, industrial, regional and mobility figures use TAMUparametric/energiapy commit `571b48255a6d6b972feb149640b03885f787bd66`. The hydrogen regions use the [corrected notebook at b4f234a](https://github.com/TAMUparametric/energiapy/blob/b4f234a140ff704244187f574de3dd75e3a36342/docs/examples/case_studies/parametric_hydrogen.ipynb).

All five graphs have transparent backgrounds. The SVG files contain vector paths with outlined text, with no embedded raster images. PDFs are vector exports for documents. PNGs are rendered at 600 dpi for applications that require raster images.

| Figure | Original PNG | High-resolution PNG |
| --- | --- | --- |
| Storage and terminal reserve | 651 × 371 | 3840 × 2160 |
| Industrial dispatch | 731 × 791 | 4320 × 4020 |
| Regional shipments | 731 × 371 | 4320 × 2160 |
| Hydrogen regions | 731 × 411 | 4320 × 2400 |
| Mobility frontier | 731 × 391 | 4320 × 2280 |

### Data sources and validation

The mobility frontier uses the numeric arrays retained in its notebook. The storage, industrial and regional figures use the original compact models. Each figure’s notebook hash in `provenance.json` identifies the notebook at its source commit. The hydrogen entry provides its own source commit and runtime.

The hydrogen model uses 9 t of water and releases 8 t of oxygen per tonne of hydrogen. The 75 MWh solar limit and the minimum water requirement intersect at 1.425 t of hydrogen and 12.825 t of water. The checks in `hydrogen_regions-evidence.json` cover both worked dispatches and water allowances below, on and above the boundary. The raw region vertices match the analytical limits within 1e-9. The plot uses PPOPT vertices rounded to eight decimal places.

### Reproduce the archived graphs

From the repository root, run the following command with Energia installed.

```sh
python tools/frontpage_figures.py build/frontpage
```

The script reads the four saved data tables and the hydrogen region geometry in this directory. It writes all 15 files to the specified output directory without running a solver or changing the notebooks. It uses the Latin Modern Roman fonts in `tools/networks/assets/fonts`.

For byte comparisons, use the versions under `export_runtime` in `provenance.json`. The other runtime entries describe the original calculations. SVG hashes under `source_export_sha256` refer to the files before the script removes trailing whitespace.
