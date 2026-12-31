# Energia high-definition front-page figures

The storage, industrial, regional and mobility figures use TAMUparametric/energiapy commit `571b48255a6d6b972feb149640b03885f787bd66`. The hydrogen regions use the [corrected notebook at b4f234a](https://github.com/TAMUparametric/energiapy/blob/b4f234a140ff704244187f574de3dd75e3a36342/docs/examples/case_studies/parametric_hydrogen.ipynb).

All five graphs have transparent backgrounds. The homepage places interactive markers over each SVG. The SVG files contain vector paths with outlined text and no embedded raster images. PDFs are vector exports for documents. PNGs are rendered at 600 dpi for applications that require raster images.

| Figure | Previous PNG | New PNG |
| --- | --- | --- |
| Storage and terminal reserve | 651 × 371 | 3840 × 2160 |
| Industrial dispatch | 731 × 791 | 4320 × 4020 |
| Regional shipments | 731 × 371 | 4320 × 2160 |
| Hydrogen regions | 731 × 411 | 4320 × 2700 |
| Mobility frontier | 731 × 391 | 4320 × 2280 |

## Data sources and validation

The mobility frontier uses the numeric arrays retained in its notebook. The storage, industrial and regional figures use the original compact models. Each figure’s notebook hash in `provenance.json` identifies the notebook at its source commit. The hydrogen entry provides its own source commit and runtime.

The hydrogen model uses 9 t of water and releases 8 t of oxygen per tonne of hydrogen. The 75 MWh solar limit and the minimum water requirement intersect at 1.425 t of hydrogen and 12.825 t of water. The checks in `hydrogen_regions-evidence.json` cover both worked dispatches and water allowances below, on and above the boundary. The raw region vertices match the analytical limits within 1e-9. The plot uses PPOPT vertices rounded to eight decimal places.

## Reproduce the graphs

From the repository root, run the following command with Energia installed.

```sh
python tools/frontpage_figures.py build/frontpage
```

The script reads the four saved data tables and the hydrogen region geometry in this directory. It writes 15 figure files and `plot_axes.json` to the specified output directory without running a solver or changing the notebooks. It uses the Latin Modern Roman fonts in `tools/networks/assets/fonts`. When updating a graph, copy its new SVG and corresponding axes together so the markers align with the plotted data.

For byte comparisons, use the versions under `export_runtime` in `provenance.json`. The other runtime entries describe the original calculations. SVG hashes under `source_export_sha256` refer to the files before the script removes trailing whitespace.

## Website display

Hover or tap a plot to inspect it in place. The buttons and arrow keys select saved hours, routes or mobility scenarios. The industrial figure highlights the same hour for both gas prices across electricity, heat and cooling.

In the hydrogen plot, stripes indicate solar alone and dots indicate solar plus wind. Set hydrogen demand and water availability with the sliders, number fields or presets. The page evaluates the notebook’s dispatch rule locally at 1 kg resolution. It hides production and cost values for infeasible requests. The original notebook checks remain in `hydrogen_regions-evidence.json`, and the current figure hashes are in `provenance.json`.

Sphinx embeds the values and axis limits on the homepage. The figures remain readable when printed or when JavaScript is disabled. To check the interactions offline, run `node tests/homepage_plots.cjs <html-output-directory>` with Playwright and Chromium installed.
