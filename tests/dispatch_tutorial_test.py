"""Verify the tutorial even on Gana versions with static plots only."""

import json
from pathlib import Path

from tools.industrial_dispatch import CASES, HOURS, SERVICES, saved_data


def test_embedded_dispatch_matches_the_archive():
    root = Path(__file__).resolve().parents[1]
    page = root / "docs/_static/plots/dispatch.html"
    html = page.read_text(encoding="utf-8")
    record = html.split('type="application/json">')[1].split("</script>")[0]
    view = json.loads(record)
    data = saved_data()
    assert view["schema"] == 1 and view["compare"]
    assert [case["name"] for case in view["cases"]] == list(CASES)
    for case in view["cases"]:
        price = CASES[case["name"]]
        assert f"Four-hour cost {data[price]['cost']:,.3f} CU" in html
        supplies = data["supplies_" + price]
        expected = {}
        for service, panel, first, second, _ in SERVICES:
            for name in (first, second):
                expected[panel, name] = supplies[service][name]
            expected[panel, "Demand"] = data["loads"][service]
        for row in case["rows"]:
            assert row["unit"] == "MWh" and row["x"] == list(map(str, HOURS))
            assert row["values"] == expected.pop((row["panel"], row["label"]))
        assert not expected
