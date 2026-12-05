"""Original-paper input completeness and chronological ramp construction."""

import runpy
from pathlib import Path

import numpy as np
from gana import V

from energia import Model, Periods

EXAMPLE = (
    Path(__file__).parents[1] / "docs/examples/case_studies/scope_three_emissions.py"
)


def test_annual_profiles_keep_original_price_amplification():
    frame, _ = runpy.run_path(str(EXAMPLE))["inputs"]()
    assert frame.shape == (8760, 4)
    assert frame["electricity"].max() == 4188.23
    assert frame["gas"].min() > 0
    assert frame["solar"].max() == frame["wind"].max() == 1


def test_ramps_include_midnight_and_exclude_year_wrap():
    module = runpy.run_path(str(EXAMPLE))
    m = Model()
    m.hour = Periods()
    m.day = 3 * m.hour
    m.year = 2 * m.day
    m.program.activity = V(m.year.i, m.day.i, m.hour.i)
    m.program.capacity = V(m.year.i)
    module["add_ramps"](m, m.program.activity, m.program.capacity, "plant", 0.05)
    rows = np.asarray(m.program.A)
    assert rows.shape == (10, 7)
    expected = []
    for hour in range(1, 6):
        row = np.zeros(7)
        row[hour], row[hour - 1], row[6] = 1, -1, -0.05
        expected.append(tuple(row))
        row = np.zeros(7)
        row[hour], row[hour - 1], row[6] = -1, 1, -0.05
        expected.append(tuple(row))
    assert {tuple(row) for row in rows} == set(expected)
