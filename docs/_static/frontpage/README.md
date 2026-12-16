# Energia high-definition front-page figures

Prepared 15 December 2026 from TAMUparametric/energiapy commit `571b48255a6d6b972feb149640b03885f787bd66`.

Use the SVG files for website display and enlarged views. They contain vector paths with outlined text, with no embedded raster images. PDFs are vector exports for documents. PNGs are rendered at 600 dpi for applications that require raster images.

| Figure | Previous PNG | New PNG |
| --- | --- | --- |
| Storage and terminal reserve | 651 × 371 | 3840 × 2160 |
| Industrial dispatch | 731 × 791 | 4320 × 4680 |
| Regional shipments | 731 × 371 | 4320 × 2160 |
| Hydrogen regions | 731 × 411 | 4320 × 2400 |
| Mobility frontier | 731 × 391 | 4320 × 2280 |

## Source and validation

The mobility frontier uses the exact numeric arrays retained in its notebook. The storage, industrial, regional, and parametric figures were regenerated from the unchanged compact source models. The available cached tables match at their saved precision. Parametric region vertices and evaluated dispatch also match the source relationships to within 1e-9. Full plotted data, region geometry, export hashes, and per-figure comparisons are included in the JSON files.

The source formulations, including the parametric notebook's legacy conversion coefficients, are preserved for this rendering update. This is a change in export quality.

## Website display

The front page displays SVG files inline and in its enlarged views, with widths controlled by CSS. Select a plot to enlarge it. The PNG and PDF exports remain in this directory. The enlarged view keeps a readable width on narrow screens without stretching a raster image.

The industrial dispatch image contains all six panels. Its enlarged vector view is useful for reading the smaller panel labels.

Trailing whitespace in the SVG exports is normalized for the repository. Their parsed elements, attributes, paths, and text are unchanged. The provenance file retains both the original export hashes and the hashes of the integrated SVGs; PNG, PDF, and plotting-data files remain byte-identical to the exports.
