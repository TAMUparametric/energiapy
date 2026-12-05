"""Plot the verified annual scenario totals with Gana's default theme."""

import argparse
import gzip
import json
from pathlib import Path

from gana.plotting import band, bar, column, line


def baseline_plot(result):
    """Display full-year activity and construction GWP for the solved baseline."""
    values = result["production"]["SMR"]
    days = [values[start : start + 24] for start in range(0, 8760, 24)]
    mean = [sum(day) / 24 for day in days]
    coordinates = list(range(365))
    activity = (
        band(
            mean,
            x=coordinates,
            lower=[min(day) for day in days],
            upper=[max(day) for day in days],
            label="Hourly range",
        )
        + line(mean, x=coordinates, label="Daily mean")
    ).with_options(xlabel="Model day", ylabel="SMR production (kg/h)")
    nonzero = {
        name: value for name, value in result["material_emissions"].items() if value > 0
    }
    construction = bar(
        [value / 1e6 for value in nonzero.values()],
        x=list(nonzero),
        label="Construction materials",
    ).with_options(xlabel="Technology", ylabel="Annual GWP (million kg CO2e)")
    return column(activity, construction)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument(
        "--output", type=Path, required=True, help="File stem, without extension"
    )
    args = parser.parse_args()
    data = args.results.read_bytes()
    results = json.loads(
        gzip.decompress(data) if args.results.suffix == ".gz" else data
    )
    optimal = [
        (0 if name == "cost" else int(name), record)
        for name, record in results.items()
        if record["status"] == "optimal"
    ]
    reductions = [reduction for reduction, _ in optimal]
    delivered = [sum(record["discharge"]["Pure Hydrogen"]) for _, record in optimal]
    cost = line(
        [record["cost"] / amount for (_, record), amount in zip(optimal, delivered)],
        x=reductions,
        label="Annual optimum",
    ).with_options(ylabel="Hydrogen cost (USD/kg)")
    gwp = line(
        [
            record["emissions"] / amount
            for (_, record), amount in zip(optimal, delivered)
        ],
        x=reductions,
        label="Original total GWP",
    ).with_options(
        xlabel="Required GWP reduction (%)", ylabel="Hydrogen GWP (kg CO2e/kg)"
    )
    plot = (
        baseline_plot(results["cost"])
        if args.baseline
        else column(cost, gwp, sharex=True)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for extension in ("png", "svg"):
        plot.save(
            str(args.output) + "." + extension, profile="print", fig_size=(7.2, 5.4)
        )


if __name__ == "__main__":
    main()
