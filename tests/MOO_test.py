from unittest.mock import patch

import pytest
from gana import inf

from energia.library.examples.energy import supermarket


@pytest.fixture
def m():
    # Preserve the reference dispatch selected by Gurobi.
    _m = supermarket()
    _m.usd.spend.opt(using="gurobi")
    _m.co2_vent.release.opt(using="gurobi")
    _m._.minimum_consumption = inf(sum(_m._.consume))
    _m._.opt(using="gurobi")
    return _m


def test_model_output(m):
    assert m.output() is None
    with patch.object(m.program, "output", wraps=m.program.output) as program_output:
        assert m.output(1, False, compare=True) is None
        program_output.assert_called_once_with(n_sol=1, compare=True)


def test_supermarket(m):
    # obj 0
    solution = m.solutions[0].asdict()
    assert solution['consume'] == pytest.approx(
        [
            0.0,
            0.0,
            32.142600002116524,
            0.0,
            0.0,
        ]
    )
    assert solution['spend'] == pytest.approx(
        [
            0.0,
            0.0,
            285.74771401881594,
            0.0,
            0.0,
            20000.0,
            482.13900003174786,
            0.0,
            0.0,
            0.0,
            0.0,
            1333.333333333314,
            28333.33333333292,
            1797.6190476226798,
            107857.14285736078,
            125.00000000023097,
            7500.000000013858,
            167714.31528571434,
        ]
    )
    assert solution['release'] == pytest.approx(
        [
            1799.9856001185253,
            2516.6666666717515,
            999.9999999999854,
            100.00000000018477,
        ]
    )
    assert solution['capacity'] == pytest.approx(
        [
            0.0,
            800.0,
            0.0,
            0.0,
            100000.0,
            333.3333333333285,
            3595.2380952453595,
            2500.0000000046193,
        ]
    )
    assert solution['x_capacity'] == pytest.approx(
        [0.0, 1.0, 0.0, 0.0]
    )
    assert solution['operate'] == pytest.approx(
        [
            0.0,
            32.142600002116524,
            0.0,
            0.0,
            333.3333333333285,
            3595.2380952453595,
            2500.0000000046193,
            0.0,
        ]
    )
    assert solution['expend'] == pytest.approx(
        [
            0.0,
            32.142600002116524,
            0.0,
            0.0,
            0.0,
            333.3333333333285,
            3595.2380952453595,
            2500.0000000046193,
        ]
    )
    assert solution['produce'] == pytest.approx(
        [
            0.0,
            0.0,
            3928.571428578688,
            2500.0000000046193,
            1799.9856001185253,
            0.0,
            0.0,
            0.0,
            0.0,
            999.9999999999854,
            2516.6666666717515,
            100.00000000018477,
        ]
    )
    # obj 1
    solution = m.solutions[1].asdict()
    assert solution['consume'] == pytest.approx(
        [
            0.0,
            0.0,
            32.14260000205713,
            0.0,
            0.0,
        ]
    )
    assert solution['spend'] == pytest.approx(
        [
            0.0,
            0.0,
            285.7477140182879,
            0.0,
            0.0,
            25000000.0,
            482.13900003085695,
            0.0,
            0.0,
            0.0,
            0.0,
            400000.0,
            28333.333333333332,
            1797.6190476190477,
            107857.14285714286,
            125.0,
            7500.0,
            25546380.981952146,
        ]
    )
    assert solution['release'] == pytest.approx(
        [
            1799.9856001151993,
            2516.6666666666665,
            1000.0,
            100.0,
        ]
    )
    assert solution['capacity'] == pytest.approx(
        [
            0.0,
            1000000.0,
            0.0,
            0.0,
            100000.0,
            100000.0,
            3595.2380952380954,
            2500.0,
        ]
    )
    assert solution['x_capacity'] == pytest.approx(
        [0.0, 1.0, 0.0, 0.0]
    )
    assert solution['operate'] == pytest.approx(
        [
            0.0,
            32.14260000205713,
            0.0,
            0.0,
            333.3333333333333,
            3595.2380952380954,
            2500.0,
            0.0,
        ]
    )
    assert solution['expend'] == pytest.approx(
        [
            0.0,
            32.14260000205713,
            0.0,
            0.0,
            0.0,
            333.3333333333333,
            3595.2380952380954,
            2500.0,
        ]
    )
    assert solution['produce'] == pytest.approx(
        [
            0.0,
            0.0,
            3928.5714285714284,
            2500.0,
            1799.9856001151993,
            0.0,
            0.0,
            0.0,
            0.0,
            1000.0,
            2516.6666666666665,
            100.0,
        ]
    )
    # obj 2
    solution = m.solutions[2].asdict()
    assert solution['consume'] == pytest.approx(
        [
            0.0,
            0.0,
            32.14260000205713,
            0.0,
            0.0,
        ]
    )
    assert solution['spend'] == pytest.approx(
        [
            0.0,
            0.0,
            285.7477140182879,
            0.0,
            0.0,
            25000000.0,
            482.13900003085695,
            0.0,
            0.0,
            0.0,
            0.0,
            400000.0,
            28333.333333333332,
            1797.6190476190477,
            107857.14285714286,
            125.0,
            7500.0,
            25546380.981952146,
        ]
    )
    assert solution['release'] == pytest.approx(
        [
            1799.9856001151993,
            2516.6666666666665,
            1000.0,
            100.0,
        ]
    )
    assert solution['capacity'] == pytest.approx(
        [
            0.0,
            1000000.0,
            0.0,
            0.0,
            100000.0,
            100000.0,
            3595.2380952380954,
            2500.0,
        ]
    )
    assert solution['x_capacity'] == pytest.approx(
        [0.0, 1.0, 0.0, 0.0]
    )
    assert solution['operate'] == pytest.approx(
        [
            0.0,
            32.14260000205713,
            0.0,
            0.0,
            333.3333333333333,
            3595.2380952380954,
            2500.0,
            0.0,
        ]
    )
    assert solution['expend'] == pytest.approx(
        [
            0.0,
            32.14260000205713,
            0.0,
            0.0,
            0.0,
            333.3333333333333,
            3595.2380952380954,
            2500.0,
        ]
    )
    assert solution['produce'] == pytest.approx(
        [
            0.0,
            0.0,
            3928.5714285714284,
            2500.0,
            1799.9856001151993,
            0.0,
            0.0,
            0.0,
            0.0,
            1000.0,
            2516.6666666666665,
            100.0,
        ]
    )
