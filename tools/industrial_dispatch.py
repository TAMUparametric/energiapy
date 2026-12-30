"""Compare two stored industrial dispatch schedules without solving the model."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from gana import plotting
from gana.plotting import Series, grid, scatter, stacked
from gana.plotting.theme import COLORS

from energia.plotting import records

SOURCE = Path(__file__).resolve().parents[1] / "docs/_static/frontpage"
BLUE, GREEN, RED, GOLD = COLORS
HOURS = (1, 2, 3, 4)
SERVICES = (
    ("power", "Electricity", "CHP", "Grid", 9),
    ("heat", "Heat", "CHP", "Boiler", 9),
    ("cooling", "Cooling", "Electric", "Absorption", 5),
)
CASES = {"25 CU/MWh": "low", "90 CU/MWh": "high"}


def saved_data(source=SOURCE):
    """Verify the archived dispatch before assigning its prices and hours."""
    manifest = json.loads((source / "provenance.json").read_text(encoding="utf-8"))
    entry = manifest["figures"]["industrial_dispatch"]["full_precision_data"]
    raw = (source / "industrial_dispatch-data.json").read_bytes()
    if sha256(raw).hexdigest() != entry["sha256"]:
        message = "The saved industrial dispatch differs from its provenance"
        raise ValueError(message)
    data = json.loads(raw)
    if tuple(data["hours"]) != HOURS:
        message = "Expected the four hours in chronological order"
        raise ValueError(message)
    return data


def _series(service, name, values):
    """Identify each output of a technology by the service it supplies."""
    if len(values) != len(HOURS):
        message = f"Expected four hourly observations for {service} {name}"
        raise ValueError(message)
    return Series(
        x=HOURS,
        values=tuple(values),
        coordinates=HOURS,
        domain=("hour",),
        key=(service, name),
        label=name,
        xlabel="Hour",
        unit="MWh",
    )


def dispatch(supplies, loads):
    """Construct one grid on the same physical scales for both gas prices."""
    panels = []
    for service, title, first, second, limit in SERVICES:
        sources = supplies[service]
        a = stacked(
            _series(service, first, sources[first]),
            color=BLUE,
            hatch="////",
        )
        boiler = second == "Boiler"
        b = stacked(
            _series(service, second, sources[second]),
            color=GOLD if boiler else GREEN,
            hatch="xxxx" if boiler else "....",
        )
        load = scatter(
            _series(service, "Demand", loads[service]),
            color=RED,
            size=38,
        )
        panel = (a + b + load).with_options(
            title=title,
            ylabel="MWh",
            xlabel="Hour" if service == "cooling" else "",
            ylim=(0, limit),
        )
        panels.append([panel])
    return grid(
        *panels,
        ticks=HOURS,
        sharex=True,
        fig_size=(4.5, 7.4),
        rc={
            "font.size": 13,
            "legend.fontsize": 10.5,
            "legend.handlelength": 1.5,
            "legend.handletextpad": 0.4,
            "legend.borderaxespad": 0.15,
            "legend.labelspacing": 0.25,
        },
    )


def from_model(model, *, n_sol=0):
    """Read the notebook's registered flows before mapping positions to hours."""
    m = model

    def hourly(sample):
        (record,) = records(sample, n_sol=n_sol)
        if record.x != tuple(range(len(HOURS))) or record.unit not in (None, "MWh"):
            message = "Expected the industrial model's four hourly energy records"
            raise ValueError(message)
        return record.values

    # CHP supplies both electricity and heat. Read each physical output.
    supplies = {
        "power": {
            "CHP": hourly(m.power.produce(m.hour, m.chp.operate)),
            "Grid": hourly(m.power.consume(m.hour)),
        },
        "heat": {
            "CHP": hourly(m.heat.produce(m.hour, m.chp.operate)),
            "Boiler": hourly(m.heat.produce(m.hour, m.boiler.operate)),
        },
        "cooling": {
            "Electric": hourly(m.cooling.produce(m.hour, m.electric_chiller.operate)),
            "Absorption": hourly(
                m.cooling.produce(m.hour, m.absorption_chiller.operate),
            ),
        },
    }
    loads = {
        service: hourly(getattr(m, service).release(m.hour)) for service, *_ in SERVICES
    }
    return dispatch(supplies, loads)


def comparison():
    """Build the interactive example only when Gana provides the exporter."""
    if not hasattr(plotting, "interactive"):
        message = "Use a Gana build with gana.plotting.interactive to export HTML"
        raise RuntimeError(message)
    data = saved_data()
    figures = {
        price: dispatch(data["supplies_" + key], data["loads"])
        for price, key in CASES.items()
    }
    captions = {
        price: f"Four-hour cost {data[key]['cost']:,.3f} CU"
        for price, key in CASES.items()
    }
    return plotting.interactive(
        figures,
        selector="Gas price",
        compare=True,
        captions=captions,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    comparison().save(parser.parse_args().output)
