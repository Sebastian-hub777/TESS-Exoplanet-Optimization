"""Tests for budget-constrained candidate selection."""

import numpy as np
import pandas as pd
import pytest

from src.optimize_budget import minmax_scale, select_greedy


def sample_candidates() -> pd.DataFrame:
    """Create a small deterministic candidate table."""
    data = pd.DataFrame(
        {
            "toi": [1.01, 2.01, 3.01, 4.01],
            "photometric_utility_score": [4.0, 3.0, 2.0, 1.0],
            "h1y_resource_hours_eff50": [4.0, 3.0, 2.0, 1.0],
        }
    )

    data["normalized_utility"] = minmax_scale(
        data["photometric_utility_score"]
    )
    data["utility_per_resource_hour"] = (
        data["normalized_utility"]
        / data["h1y_resource_hours_eff50"]
    )

    return data


def test_minmax_scale_bounds():
    scaled = minmax_scale(
        pd.Series([10.0, 20.0, 30.0])
    )

    assert scaled.min() == pytest.approx(0.0)
    assert scaled.max() == pytest.approx(1.0)


def test_selection_respects_budget():
    selected = select_greedy(
        sample_candidates(),
        budget=5.0,
    )

    used = selected[
        "h1y_resource_hours_eff50"
    ].sum()

    assert used <= 5.0 + 1e-9
    assert selected[
        "cumulative_resource_hours"
    ].max() <= 5.0 + 1e-9


def test_selection_has_unique_toi():
    selected = select_greedy(
        sample_candidates(),
        budget=10.0,
    )

    assert not selected["toi"].duplicated().any()


def test_selection_order_is_consecutive():
    selected = select_greedy(
        sample_candidates(),
        budget=10.0,
    )

    assert selected["selection_order"].tolist() == list(
        range(1, len(selected) + 1)
    )


def test_nonpositive_budget_raises_error():
    with pytest.raises(
        ValueError,
        match="Budget must be positive",
    ):
        select_greedy(
            sample_candidates(),
            budget=0.0,
        )


def test_constant_utility_raises_error():
    with pytest.raises(
        ValueError,
        match="no positive variation",
    ):
        minmax_scale(
            pd.Series([1.0, 1.0, 1.0])
        )


def test_nonfinite_utility_raises_error():
    with pytest.raises(
        ValueError,
        match="non-finite",
    ):
        minmax_scale(
            pd.Series([1.0, np.nan, 3.0])
        )