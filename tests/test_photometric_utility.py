import pandas as pd
import pytest

from src.photometric_utility import (
    calculate_photometric_utility,
    robust_scale,
)


def sample_data():
    return pd.DataFrame(
        {
            "toi": [1.01, 2.01, 3.01, 4.01],
            "st_tmag": [8.0, 10.0, 12.0, 14.0],
            "transit_depth_ppm": [500.0, 1000.0, 5000.0, 20000.0],
        }
    )


def test_score_is_complete_and_finite():
    result = calculate_photometric_utility(sample_data())

    assert len(result) == 4
    assert result["photometric_utility_score"].notna().all()
    assert result["photometric_utility_rank"].min() == 1


def test_weights_are_normalized():
    data = sample_data()

    result_a = calculate_photometric_utility(
        data,
        depth_weight=1,
        brightness_weight=1,
    )
    result_b = calculate_photometric_utility(
        data,
        depth_weight=0.5,
        brightness_weight=0.5,
    )

    scores_a = result_a.set_index("toi")["photometric_utility_score"]
    scores_b = result_b.set_index("toi")["photometric_utility_score"]

    pd.testing.assert_series_equal(scores_a, scores_b)


def test_missing_column_raises_error():
    data = sample_data().drop(columns="st_tmag")

    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_photometric_utility(data)


def test_nonpositive_depth_raises_error():
    data = sample_data()
    data.loc[0, "transit_depth_ppm"] = 0

    with pytest.raises(ValueError, match="must be positive"):
        calculate_photometric_utility(data)


def test_zero_weights_raise_error():
    with pytest.raises(ValueError, match="At least one weight"):
        calculate_photometric_utility(
            sample_data(),
            depth_weight=0,
            brightness_weight=0,
        )