# Energia high-definition front-page figures

The storage, industrial, regional and mobility figures use TAMUparametric/energiapy commit `571b48255a6d6b972feb149640b03885f787bd66`. The hydrogen regions use the [corrected notebook at b4f234a](https://github.com/TAMUparametric/energiapy/blob/b4f234a140ff704244187f574de3dd75e3a36342/docs/examples/case_studies/parametric_hydrogen.ipynb).

Use the SVG files for website display and enlarged views. They contain vector paths with outlined text, with no embedded raster images. PDFs are vector exports for documents. PNGs are rendered at 600 dpi for applications that require raster images.

| Figure | Previous PNG | New PNG |
| --- | --- | --- |
| Storage and terminal reserve | 651 × 371 | 3840 × 2160 |
| Industrial dispatch | 731 × 791 | 4320 × 4680 |
| Regional shipments | 731 × 371 | 4320 × 2160 |
| Hydrogen regions | 731 × 411 | 4320 × 2400 |
| Mobility frontier | 731 × 391 | 4320 × 2280 |

## Source and validation

The mobility frontier uses the numeric arrays retained in its notebook. The storage, industrial and regional figures use the original compact models. Each figure’s notebook hash in `provenance.json` identifies the notebook at its source commit. The hydrogen entry provides its own source commit and runtime.

The hydrogen model uses 9 t of water and releases 8 t of oxygen per tonne of hydrogen. The 75 MWh solar limit and the minimum water requirement intersect at 1.425 t of hydrogen and 12.825 t of water. The checks in `hydrogen_regions-evidence.json` cover both worked dispatches and water allowances below, on and above the boundary. The raw region vertices match the analytical limits within 1e-9. The plot uses PPOPT vertices rounded to eight decimal places.

To reproduce the hydrogen exports, run the linked notebook and use its final plot object in the directory where the files should be written.

```python
for extension in ("svg", "pdf", "png"):
    domain_plot.save(
        f"hydrogen_regions.{extension}", fig_size=(7.2, 4.0), dpi=600,
        rc={"svg.hashsalt": "hydrogen_regions"},
    )
```

For byte comparisons, use the recorded package versions and set `SOURCE_DATE_EPOCH` to the source commit’s Unix timestamp before starting Python. These exports use `LMRoman5-Regular`. A different Matplotlib font cache can select another Latin Modern face and change the file hashes without changing the data. The SVG in the repository has trailing whitespace removed.

## Website display

The front page displays SVG files inline and in its enlarged views, with widths controlled by CSS. Select a plot to enlarge it. The PNG and PDF exports remain in this directory. The enlarged view keeps a readable width on narrow screens without stretching a raster image.

The industrial dispatch image contains all six panels. Its enlarged vector view is useful for reading the smaller panel labels.
