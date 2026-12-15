"""Check what the representative hours preserve and where dispatch differs."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_chronology_and_weighted_purchases(tmp_path, monkeypatch):
    """In hour 6 the plant can produce 24 MWh, but only 22 MWh can be used."""
    # This example is one directory above the application notebooks.
    example = run_application("../temporal_clustering", tmp_path, monkeypatch)
    model = example["m"]
    assert model.y / model.h == 8760
    hour = example["clustered"].h
    assert hour.weight == 1
    periods = example["weighted_periods"]
    assert all(period.true_size == hour.true_size for period in periods)

    data = example["data"]
    normalized = example["normalized"]
    assert normalized.index.equals(data.index)
    assert normalized.columns.equals(data.columns)
    labels = example["labels"]
    weights = example["weights"]
    assert sum(weights) == len(data)
    np.testing.assert_allclose(weights, [4, 4], rtol=1e-7, atol=1e-6)
    assert [period.weight for period in periods] == weights
    for group, selected in enumerate(example["selected_hours"]):
        members = np.flatnonzero(labels == group)
        assert labels[selected] == group
        assert np.all(np.diff(members) == 1)
        assert weights[group] == len(members)

    means = example["means"]
    assert np.allclose(np.array(weights) @ means, data.sum().to_numpy())
    assert np.allclose(example["representatives"], means)
    profiles = [
        (data.to_numpy(), [1] * 8, "full"),
        (example["representatives"], weights, "selected"),
        (means, weights, "mean"),
    ]
    for profile, counts, case in profiles:
        # Solar is free. Only a positive hourly shortfall requires a purchase.
        expected = np.maximum(0, profile[:, 0] - 30 * profile[:, 1])
        bought = example[f"{case}_grid"]
        generation = example[f"{case}_pv"]
        assert np.allclose(bought, expected)
        assert np.allclose(generation + bought, profile[:, 0])
        cost = 50 * np.dot(counts, expected)
        assert isclose(example[f"{case}_cost"], cost, abs_tol=1e-6)

    # The second group loses the 2 MWh shortfall at hour 4 and surplus at hour 6.
    np.testing.assert_allclose(
        30 * data["Solar"] - example["full_pv"], [0] * 6 + [2, 0], atol=1e-6
    )
    np.testing.assert_allclose(
        [example["full"], example["selected"], example["averaged"]],
        [10, 8, 8],
        rtol=1e-7,
        atol=1e-6,
    )
