"""Integration tests for photometric and observational-cost data."""

from pathlib import Path

import pandas as pd
import pytest

from src.integrate_candidates import (
    normalize_toi,
    validate_columns,
)


INTEGRATED_FILE = Path(
    "data/processed/integrated_candidates.csv"
)


@pytest.fixture(scope="module")
def integrated_data() -> pd.DataFrame:
    """Load the integrated dataset once for all tests."""
    if not INTEGRATED_FILE.exists():
        pytest.fail(
            f"Missing integration output: {INTEGRATED_FILE}"
        )

    return pd.read_csv(INTEGRATED_FILE)


def test_integrated_output_has_expected_rows(
    integrated_data: pd.DataFrame,
):
    """Integration must preserve the complete TOI population."""
    assert len(integrated_data) == 8175


def test_integrated_output_has_unique_toi(
    integrated_data: pd.DataFrame,
):
    """Each candidate must appear exactly once."""
    assert integrated_data["toi"].notna().all()
    assert not integrated_data["toi"].duplicated().any()
    assert integrated_data["toi"].nunique() == 8175


def test_all_toi_have_cost_table_match(
    integrated_data: pd.DataFrame,
):
    """Every photometric TOI must match the cost table."""
    assert "cost_match_found" in integrated_data.columns
    assert integrated_data["cost_match_found"].all()
    assert int(
        integrated_data["cost_match_found"].sum()
    ) == 8175


def test_expected_valid_h1_cost_count(
    integrated_data: pd.DataFrame,
):
    """The audited number of valid H1 costs must be preserved."""
    assert "valid_h1y_cost" in integrated_data.columns

    valid = integrated_data["valid_h1y_cost"].eq(True)

    assert int(valid.sum()) == 8034
    assert int((~valid).sum()) == 141


def test_valid_costs_are_positive_and_finite(
    integrated_data: pd.DataFrame,
):
    """Every optimization-eligible cost must be positive."""
    valid = integrated_data.loc[
        integrated_data["valid_h1y_cost"].eq(True)
    ]

    cost = valid["h1y_resource_hours_eff50"]

    assert cost.notna().all()
    assert cost.gt(0).all()
    assert cost.map(
        lambda value: pd.notna(value)
        and float("-inf") < value < float("inf")
    ).all()


def test_valid_candidates_have_utility_ratio(
    integrated_data: pd.DataFrame,
):
    """Eligible candidates must have a finite utility/cost ratio."""
    valid = integrated_data.loc[
        integrated_data["valid_h1y_cost"].eq(True)
    ]

    ratio = valid["utility_per_h1_resource_hour"]

    assert ratio.notna().all()
    assert ratio.map(
        lambda value: float("-inf") < value < float("inf")
    ).all()


def test_normalize_toi_handles_numeric_strings():
    """Numeric TOI strings must produce consistent join keys."""
    values = pd.Series(["100.01", "200.02", 300.03])

    normalized = normalize_toi(values)

    assert normalized.tolist() == [
        100.01,
        200.02,
        300.03,
    ]


def test_normalize_toi_rejects_invalid_identifier():
    """Non-numeric TOI identifiers must be rejected."""
    values = pd.Series(["100.01", "invalid"])

    with pytest.raises(
        ValueError,
        match="invalid TOI identifiers",
    ):
        normalize_toi(values)


def test_validate_columns_rejects_missing_column():
    """Missing integration fields must raise a clear error."""
    data = pd.DataFrame(
        {
            "toi": [100.01],
            "photometric_utility_score": [0.5],
        }
    )

    with pytest.raises(
        ValueError,
        match="missing columns",
    ):
        validate_columns(
            data,
            {
                "toi",
                "photometric_utility_score",
                "h1y_resource_hours_eff50",
            },
            "Test table",
        )