"""Render the five homepage graphs from the saved case study results."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from gana.plotting import style_context
from gana.plotting.theme import COLORS, INK
from matplotlib.legend_handler import HandlerTuple
from matplotlib.patches import Patch
from matplotlib.text import Text

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/_static/frontpage"
FONTS = ROOT / "tools/networks/assets/fonts"
BLUE, GREEN, RED, GOLD = COLORS
STYLE = {
    "font.size": 16,
    "axes.titlesize": 17,
    "axes.linewidth": 1,
    "xtick.labelsize": 15,
    "ytick.labelsize": 15,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "hatch.linewidth": 1,
    "lines.linewidth": 2,
    "legend.frameon": False,
    "legend.fontsize": 15,
    "legend.handlelength": 1.8,
    "legend.handletextpad": 0.55,
    "legend.columnspacing": 1.15,
    "legend.borderaxespad": 0,
    "legend.borderpad": 0,
    "legend.labelspacing": 0.4,
    "axes.axisbelow": True,
    "savefig.transparent": True,
    "figure.facecolor": "none",
    "axes.facecolor": "none",
    "figure.constrained_layout.use": False,
    "svg.hashsalt": "energia-homepage",
}


def data(filename):
    """Read the full-precision values used for the homepage."""
    return json.loads((SOURCE / filename).read_text(encoding="utf-8"))


def storage_inventory():
    """The two inventories coincide through hour five."""
    schedules = data("storage_inventory-data.json")
    fig, ax = plt.subplots(figsize=(6.4, 3.6), layout="constrained")
    hours = [0, *schedules["empty"]["index"]]
    empty, reserve = (
        [0, *(row[case["columns"].index("Inventory")] for row in case["values"])]
        for case in (schedules["empty"], schedules["reserve"])
    )
    ax.plot(hours, empty, "o-", color=BLUE, markersize=6, label="Finish empty")
    # Draw the dashed line only where the schedules differ.
    ax.plot(hours[-2:], reserve[-2:], "--", color=GREEN, linewidth=2.3)
    ax.plot(
        hours,
        reserve,
        "o",
        markerfacecolor="none",
        markersize=9,
        markeredgewidth=1.6,
        color=GREEN,
    )
    ax.plot(
        [],
        [],
        "o--",
        color=GREEN,
        markerfacecolor="none",
        markersize=8,
        markeredgewidth=1.6,
        label="Keep 3 MWh",
    )
    ax.hlines(8, 0, 6, color=RED, linestyle="-.", linewidth=1.8)
    ax.text(0, 8.24, "Capacity", color=INK, va="bottom", fontsize=15)
    ax.set(
        xlabel="Hour ending",
        ylabel="Inventory (MWh)",
        xticks=hours,
        yticks=range(0, 9, 2),
        ylim=(-0.6, 9.5),
        xlim=(-0.22, 6.23),
    )
    ax.legend(loc="upper right", bbox_to_anchor=(0.97, 0.745))
    return fig


def stacked_bars(ax, x, layers, width):
    """Use matching hatch patterns for each supply source and its legend key."""
    bottom = np.zeros(len(x))
    keys = []
    for values, color, hatch in layers:
        style = {
            "facecolor": "none",
            "edgecolor": color,
            "hatch": hatch,
            "linewidth": 0,
        }
        edge = {"facecolor": "none", "edgecolor": INK, "linewidth": 0.9}
        ax.bar(x, values, width, bottom=bottom, **style)
        ax.bar(x, values, width, bottom=bottom, **edge)
        keys.append((Patch(**style), Patch(**edge)))
        bottom += values
    return keys


def dispatch_row(ax, x, results, service):
    """Compare supply and load for one service at both gas prices."""
    key, title, *styles = service
    low, high = results["supplies_low"][key], results["supplies_high"][key]
    layers = [(low[k] + high[k], *style) for k, style in zip(low, styles, strict=True)]
    boxes = stacked_bars(ax, x, layers, 0.71)
    (load,) = ax.plot(
        x,
        results["loads"][key] * 2,
        "o",
        markersize=7.5,
        markeredgewidth=2,
        markerfacecolor="none",
        color=RED,
    )
    ax.set_xlim(0.35, 9.65)
    ax.set_ylim(0, 4 if key == "cooling" else 8)
    ax.set_yticks([0, 2, 4] if key == "cooling" else [0, 4, 8])
    ax.axvline(5, color=INK, alpha=0.28, linewidth=0.9, linestyle=":")
    ax.set_title(f"{title} (MWh)", loc="left", pad=12, fontsize=17, color=INK)
    ax.legend(
        [*boxes, load],
        [*low, "Load"],
        ncols=3,
        loc="lower right",
        bbox_to_anchor=(1, 1.1),
        handler_map={tuple: HandlerTuple(ndivide=1, pad=0)},
    )


def industrial_dispatch():
    """Compare hourly electricity, heat and cooling supply at two gas prices."""
    results = data("industrial_dispatch-data.json")
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(7.2, 6.7), layout="none")
    fig.subplots_adjust(left=0.07, right=0.988, top=0.838, bottom=0.109, hspace=0.53)
    hours = results["hours"]
    x = np.array([*hours, *(h + len(hours) + 1 for h in hours)])
    for center, price in zip((0.235, 0.765), (25, 90), strict=True):
        axes[0].text(
            center,
            1.61,
            f"Gas at {price} CU/MWh",
            fontsize=18,
            ha="center",
            color=plt.rcParams["axes.titlecolor"],
            fontweight="bold",
            transform=axes[0].transAxes,
        )
    services = (
        ("power", "Electricity", (BLUE, "////"), (GREEN, "....")),
        ("heat", "Heat", (BLUE, "////"), (GOLD, "xxx")),
        ("cooling", "Cooling", (BLUE, "////"), (GREEN, "....")),
    )
    for ax, service in zip(axes, services, strict=True):
        dispatch_row(ax, x, results, service)
    axes[-1].set_xticks(x, hours * 2)
    axes[-1].set_xlabel("Hour")
    return fig


def regional_shipments():
    """Keep daily shipments separate for each carrier and origin."""
    scenarios = data("regional_shipments-data.json")["scenarios"]
    values = np.asarray(scenarios["values"])
    x = [0, 1]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6), layout="none")
    fig.subplots_adjust(left=0.113, right=0.986, bottom=0.14, top=0.743, wspace=0.43)
    for ax, mode, title, unit in zip(
        axes,
        ("rail", "grid"),
        ("Hydrogen by rail", "Electricity by grid"),
        ("Tonnes per day", "MWh per day"),
        strict=True,
    ):
        layers = [
            (values[:, scenarios["columns"].index(f"{city} {mode}")], color, pattern)
            for city, color, pattern in (
                ("houston", BLUE, "////"),
                ("san_diego", GREEN, "...."),
            )
        ]
        keys = stacked_bars(ax, x, layers, 0.67)
        ax.set_title(title, pad=10)
        ax.set_ylabel(unit)
        ax.set_xticks(x, ["Rail only", "Rail + grid"])
        ax.set_yticks(range(0, 41, 10) if mode == "rail" else range(0, 601, 150))
    fig.legend(
        keys,
        ["Houston", "San Diego"],
        loc="upper center",
        bbox_to_anchor=(0.53, 0.986),
        ncols=2,
        handler_map={tuple: HandlerTuple(ndivide=1, pad=0)},
    )
    return fig


def hydrogen_regions():
    """Hatch the two distinct PPOPT regions as in the hydrogen notebook."""
    geometry = data("hydrogen_regions-geometry.json")
    fig, ax = plt.subplots(figsize=(7.2, 4.5), layout="constrained")
    keys = []
    for region, color, hatch in zip(
        geometry["plotted_regions"],
        (BLUE, GREEN),
        ("////", "...."),
        strict=True,
    ):
        vertices = np.array(region["vertices"])
        pattern = {
            "facecolor": "none",
            "edgecolor": color,
            "hatch": hatch,
            "linewidth": 0,
        }
        edge = {"facecolor": "none", "edgecolor": INK, "linewidth": 1}
        ax.fill(*vertices.T, **pattern)
        ax.fill(*vertices.T, **edge)
        keys.append((Patch(**pattern), Patch(**edge)))
    (points,) = ax.plot(
        *np.asarray(geometry["evaluated_parameter_points"]).T,
        "o",
        color=RED,
        markerfacecolor="white",
        markeredgewidth=2,
        markersize=8,
    )
    ax.set(
        xlabel=geometry["axes"][0],
        ylabel=geometry["axes"][1],
        xlim=(0.5, 2.5),
        xticks=[0.5, 1, 1.425, 2, 2.5],
        xticklabels=["0.5", "1", "1.425", "2", "2.5"],
        ylim=(6, 28),
        yticks=[6, 10, 15, 20, 25, 28],
    )
    ax.text(2.04, 10.6, "Insufficient water", ha="center", va="center", fontsize=15)
    ax.legend(
        [*keys, points],
        ["Solar only", "Solar + wind", "Evaluated"],
        ncols=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.055),
        handler_map={tuple: HandlerTuple(ndivide=1, pad=0)},
    )
    return fig


def mobility_frontier():
    """Annual system cost at each required reduction in global warming potential."""
    values = data("mobility_frontier-data.json")
    fig, ax = plt.subplots(figsize=(7.2, 3.8), layout="constrained")
    ax.plot(
        values["plotted_x"],
        values["plotted_y"],
        "o-",
        color=BLUE,
        label="Annual optimum",
        markersize=7,
    )
    ax.set(xlabel="Required GWP reduction (%)", ylabel="Annual cost (billion USD)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.025, 0.905))
    return fig


def svg_axes(fig):
    """Map the data limits onto the actual SVG, including constrained layout."""
    width, height = fig.get_size_inches() * 72
    panels = []
    for ax in fig.axes:
        box = ax.get_position()
        bounds = (
            box.x0 * width,
            (1 - box.y1) * height,
            box.width * width,
            box.height * height,
        )
        panels.append(
            {
                "bounds": [round(float(value), 6) for value in bounds],
                "x": list(ax.get_xlim()),
                "y": list(ax.get_ylim()),
            },
        )
    return {"viewBox": [0, 0, round(width, 6), round(height, 6)], "panels": panels}


def export(fig, path):
    """Keep the background transparent across vector and raster formats."""
    for ax in fig.axes:
        ax.grid(axis="y", color=INK, linewidth=0.7, alpha=0.14)
    for text in fig.findobj(Text):
        weight = "bold" if text.get_weight() == "bold" else "regular"
        style = text.get_fontproperties().copy()
        style.set_file(FONTS / f"lmroman10-{weight}.otf")
        text.set_fontproperties(style)
    svg = path.with_suffix(".svg")
    fig.savefig(svg, metadata={"Date": None})
    axes = svg_axes(fig)
    lines = svg.read_text(encoding="utf-8").splitlines()
    svg.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")
    fig.savefig(path.with_suffix(".pdf"), metadata={"CreationDate": None})
    fig.savefig(path.with_suffix(".png"), dpi=600)
    return axes


def main():
    """Use the same data and geometry for all transparent exports."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    axes = {}
    with style_context(overrides=STYLE):
        for draw in (
            storage_inventory,
            industrial_dispatch,
            regional_shipments,
            hydrogen_regions,
            mobility_frontier,
        ):
            fig = draw()
            try:
                axes[draw.__name__] = export(fig, output / draw.__name__)
            finally:
                plt.close(fig)
    (output / "plot_axes.json").write_text(
        json.dumps(axes, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
