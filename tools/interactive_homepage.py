"""Export the figures defined in Energia's case studies as offline Gana views."""

import argparse
import json
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from gana import plotting
from IPython.core.interactiveshell import InteractiveShell
from IPython.display import display
from IPython.utils.capture import capture_output

CASES = Path(__file__).resolve().parents[1] / "docs/examples/case_studies"
FIGURES = {
    "storage_inventory": ("storage_chronology", "stocks"),
    "industrial_dispatch": ("industrial_energy_hub", "panels"),
    "regional_shipments": ("multilocation_hydrogen", "shipment_plot"),
    "hydrogen_regions": ("parametric_hydrogen", "domain_plot"),
    "mobility_frontier": ("materials_mobility_nexus", "mobility_frontier_plot"),
}


def notebook_plot(notebook, name):
    """Execute the checked-in example up to its figure in an isolated directory."""
    cells = json.loads((CASES / f"{notebook}.ipynb").read_text(encoding="utf-8"))[
        "cells"
    ]
    shell = InteractiveShell()
    if name == "mobility_frontier_plot":
        # This study keeps its original Pareto frontier as literals in the notebook.
        shell.push({"line": plotting.line, "display": display, "pd": pd})
        cells = [
            c
            for c in cells
            if "".join(c["source"]).startswith(
                ("mobility_frontier =", "mobility_frontier_plot ="),
            )
        ]
    with TemporaryDirectory() as directory, chdir(directory), capture_output():
        for cell in cells:
            if cell["cell_type"] != "code":
                continue
            shell.run_cell("".join(cell["source"]), silent=True).raise_error()
            if name in shell.user_ns:
                return shell.user_ns[name]
    message = f"{notebook} did not construct {name}"
    raise ValueError(message)


def homepage_plot(name):
    """Preserve the notebook layers and set the size and typography for the page."""
    figure = notebook_plot(*FIGURES[name])
    style = {
        "svg.hashsalt": "energia",
        "savefig.transparent": True,
        "font.size": 14,
        "legend.fontsize": 11,
        "legend.frameon": False,
        "legend.labelspacing": 0.25,
        "legend.handlelength": 1.5,
    }
    if name == "industrial_dispatch":
        return plotting.grid(
            *figure,
            ticks=[1, 2, 3, 4],
            fig_size=(7.2, 7.8),
            rc={**style, "font.size": 12, "axes.titlesize": 12, "legend.fontsize": 9},
        )
    if name == "regional_shipments":
        return plotting.grid(
            *figure.rows,
            **figure.options,
            rc={**style, "font.size": 11, "axes.titlesize": 12, "legend.fontsize": 9},
        )
    if name == "mobility_frontier":
        return figure.with_options(fig_size=(7.2, 3.8), legend=False, rc=style)
    if name == "hydrogen_regions":
        return figure.with_options(
            fig_size=(7.2, 4.5),
            rc={**style, "legend.loc": "lower right"},
        )
    return figure.with_options(rc={**style, "legend.loc": "center right"})


def main():
    """Save self-contained views without modifying the source notebooks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name in FIGURES:
        plotting.interactive(homepage_plot(name)).save(output / f"{name}.html")


if __name__ == "__main__":
    main()
