"""Check the numerical behavior of the original Energia utility imports."""

import numpy as np
import pandas as pd

from energia.utils.data import remove_outliers
from energia.utils.math import find_euclidean_distance, generate_connectivity_matrix


def test_distance_preserves_squared_distance():
    """The historical function returns the sum of squared differences."""
    assert find_euclidean_distance([1, 1], [4, 5]) == 25


def test_connectivity_links_only_adjacent_periods():
    expected = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
    np.testing.assert_array_equal(generate_connectivity_matrix(3), expected)


def test_outlier_replacement_preserves_keywords_and_mutates_in_place():
    profile = pd.DataFrame({"load": [1.0, 20.0, 3.0]})
    result = remove_outliers(profile, sd_cuttoff=1, mean_range=1)

    assert result is profile
    assert profile["load"].tolist() == [1.0, 2.0, 3.0]
