"""Plot the verified annual scenario totals with Gana's default theme."""

import argparse
import gzip
import json
from pathlib import Path

from gana.plotting import column, line


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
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
    plot = column(cost, gwp, sharex=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for extension in ("png", "svg"):
        plot.save(
            str(args.output) + "." + extension, profile="print", fig_size=(7.2, 5.4)
        )


if __name__ == "__main__":
    main()
