"""Keep native notebook exports in agreement with the archived Energia results."""

import json
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parents[1] / "docs/_static"
HOME = STATIC / "plots/homepage"


def rows(name):
    html = (HOME / f"{name}.html").read_text(encoding="utf-8")
    assert 'src="data:image/svg+xml;base64,' in html
    record = html.split('<script type="application/json">')[1].split("</script>")[0]
    view = json.loads(record)
    assert view["schema"] == 1
    (case,) = view["cases"]
    return case["rows"]


def archive(name):
    return json.loads(
        (STATIC / f"frontpage/{name}-data.json").read_text(encoding="utf-8")
    )


def test_inventory_and_terminal_levels():
    name = "storage_inventory"
    schedules = archive(name)
    empty, reserve, capacity = rows(name)
    assert capacity["values"] == [8] * 7
    for row, key in [(empty, "empty"), (reserve, "reserve")]:
        schedule = schedules[key]
        column = schedule["columns"].index("Inventory")
        assert row["x"] == ["0", *map(str, schedule["index"])]
        assert row["values"] == pytest.approx(
            [0, *(v[column] for v in schedule["values"])]
        )


def test_dispatch_panels_share_hours_and_match_both_cost_cases():
    name = "industrial_dispatch"
    data = archive(name)
    expected = {}
    for price, key in [(25, "low"), (90, "high")]:
        for service, title in [
            ("power", "Electricity"),
            ("heat", "Heat"),
            ("cooling", "Cooling"),
        ]:
            values = dict(data["supplies_" + key][service], Load=data["loads"][service])
            for label, series in values.items():
                expected[f"{title}, gas at {price}", label] = series
    for row in rows(name):
        assert row["unit"] == "MWh"
        assert row["x"] == list(map(str, data["hours"]))
        assert row["values"] == pytest.approx(
            expected.pop((row["panel"], row["label"])), abs=1e-8
        )
    assert not expected


def test_shipments_before_losses_and_mobility_frontier():
    name = "regional_shipments"
    data = archive(name)["scenarios"]
    labels = ["houston rail", "san_diego rail", "houston grid", "san_diego grid"]
    for row, label in zip(rows(name), labels, strict=True):
        column = data["columns"].index(label)
        assert row["values"] == pytest.approx(
            [v[column] for v in data["values"]], abs=1e-8
        )
    name = "mobility_frontier"
    (row,) = rows(name)
    assert list(map(float, row["x"])) == archive(name)["plotted_x"]
    assert row["values"] == archive(name)["plotted_y"]


def test_map_uses_both_parameters_and_the_original_solution_boundaries():
    (row,) = rows("hydrogen_regions")
    geometry = json.loads(
        (STATIC / "frontpage/hydrogen_regions-geometry.json").read_text(
            encoding="utf-8"
        )
    )
    assert row["points"] == geometry["evaluated_parameter_points"]
    assert row["limits"] == [[0.5, 2.5], [6, 28]]
    for area, expected in zip(
        row["regions"], geometry["source_derived_reference_polygons"], strict=True
    ):
        vertices = area["vertices"]
        assert len(vertices) == len(expected)
        for x, y in expected:
            assert any(abs(u - x) < 1e-9 and abs(v - y) < 1e-9 for u, v in vertices)
