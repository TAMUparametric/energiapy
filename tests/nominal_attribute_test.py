"""Quarterly demand bounds with and without nominal scaling."""

import pytest

from energia import Model, Periods, Resource


@pytest.mark.parametrize(
    "options, expected",
    [
        ({"demand_nom": 180}, [135, 157.5, 180, 67.5]),
        ({"demand_nominal": 180}, [135, 157.5, 180, 67.5]),
        ({"demand_nom": 90, "demand_nominal": 180}, [135, 157.5, 180, 67.5]),
        ({"demand_nominal": 180, "demand_nom": 90}, [135, 157.5, 180, 67.5]),
        ({"demand_nom": 80, "demand_normalize": False}, [60, 70, 80, 30]),
        ({"demand_norm": True}, [0.75, 0.875, 1, 0.375]),
        ({}, [0.6, 0.7, 0.8, 0.3]),
    ],
)
def test_quarterly_demand(options, expected):
    m = Model()
    m.quarters = Periods()
    m.year = 4 * m.quarters
    m.power = Resource(demand_min=[0.6, 0.7, 0.8, 0.3], **options)
    m.power.consume(m.quarters) <= 300

    delivery = m.power.release(m.quarters)
    delivery.opt()
    assert delivery.output(aslist=True) == pytest.approx(expected)
