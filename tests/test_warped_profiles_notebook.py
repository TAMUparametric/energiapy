"""Check the alignment, reduction and delivered energy in both profile dispatches."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_alignment_and_weighted_daily_delivery(tmp_path, monkeypatch):
    case = run_application("warped_profiles", tmp_path, monkeypatch)
    detailed, reference = case["detailed"], case["reference"]
    path = case["path"]
    assert path[0] == (0, 0)
    assert path[-1] == (len(detailed) - 1, len(reference) - 1)

    weights = case["weights"]
    assert sum(weights) == len(detailed)
    assert np.allclose(weights @ case["reduced"], detailed.sum(axis=0))

    for name in ("Detailed", "Reduced"):
        model = case["cases"][name]
        _, occurrences = case["inputs"][name]
        delivered = model.power.release(model.block).output(aslist=True)
        daily = sum(2 * w * value for w, value in zip(occurrences, delivered, strict=True))
        assert isclose(daily, 2 * detailed[:, 0].sum())
