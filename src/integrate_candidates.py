"""Integrate photometric utility with observational cost and coverage."""

from pathlib import Path

import numpy as np
import pandas as pd


PHOTOMETRIC_FILE = Path(
    "data/processed/toi_photometric_scored.csv"
)

COST_FILE = Path(
    "data/processed/toi_observational_cost.csv"
)

OUTPUT_FILE = Path(
    "data/processed/integrated_candidates.csv"
)

REQUIRED_PHOTOMETRIC_COLUMNS = {
    "toi",
    "st_tmag",
    "transit_depth_ppm",
    "photometric_utility_score",
    "photometric_utility_rank",
}

REQUIRED_COST_COLUMNS = {
    "toi",
    "eligible_coverage_cost",
    "duration_hours_used",
    "h1y_resource_hours_eff50",
    "h3y_resource_hours_eff50",
    "h5y_resource_hours_eff50",
}


def validate_columns(
    data: pd.DataFrame,
    required: set[str],
    data_name: str,
) -> None:
    """Raise an error if required columns are absent."""
    missing = required.difference(data.columns)

    if missing:
        raise ValueError(
            f"{data_name} is missing columns: "
            f"{sorted(missing)}"
        )


def normalize_toi(series: pd.Series) -> pd.Series:
    """Normalize TOI identifiers for a reliable join."""
    numeric = pd.to_numeric(series, errors="coerce")

    if numeric.isna().any():
        invalid_count = int(numeric.isna().sum())
        raise ValueError(
            f"Found {invalid_count} invalid TOI identifiers."
        )

    return numeric.round(5)


def main() -> None:
    photometric = pd.read_csv(PHOTOMETRIC_FILE)
    costs = pd.read_csv(COST_FILE)

    validate_columns(
        photometric,
        REQUIRED_PHOTOMETRIC_COLUMNS,
        "Photometric table",
    )
    validate_columns(
        costs,
        REQUIRED_COST_COLUMNS,
        "Observational-cost table",
    )

    photometric = photometric.copy()
    costs = costs.copy()

    photometric["toi_key"] = normalize_toi(
        photometric["toi"]
    )
    costs["toi_key"] = normalize_toi(costs["toi"])

    photometric_duplicates = int(
        photometric["toi_key"].duplicated().sum()
    )
    cost_duplicates = int(
        costs["toi_key"].duplicated().sum()
    )

    if photometric_duplicates:
        raise ValueError(
            "Photometric table contains "
            f"{photometric_duplicates} duplicate TOI keys."
        )

    if cost_duplicates:
        raise ValueError(
            "Cost table contains "
            f"{cost_duplicates} duplicate TOI keys."
        )

    cost_columns = [
        "toi_key",
        "eligible_coverage_cost",
        "coverage_cost_exclusion_reason",
        "duration_hours_used",
        "h1y_coverage_hours_base",
        "h1y_resource_hours_eff50",
        "h3y_coverage_hours_base",
        "h3y_resource_hours_eff50",
        "h5y_coverage_hours_base",
        "h5y_resource_hours_eff50",
    ]

    available_cost_columns = [
        column
        for column in cost_columns
        if column in costs.columns
    ]

    integrated = photometric.merge(
        costs[available_cost_columns],
        on="toi_key",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    integrated["cost_match_found"] = (
        integrated["_merge"] == "both"
    )
    integrated = integrated.drop(columns="_merge")

    integrated["valid_h1y_cost"] = (
        integrated["eligible_coverage_cost"].fillna(False)
        & integrated["h1y_resource_hours_eff50"].gt(0)
        & np.isfinite(
            integrated["h1y_resource_hours_eff50"]
        )
    )

    valid_costs = integrated.loc[
        integrated["valid_h1y_cost"],
        "h1y_resource_hours_eff50",
    ]

    if valid_costs.empty:
        raise ValueError(
            "No valid positive H1 resource costs were found."
        )

    integrated["utility_per_h1_resource_hour"] = np.nan

    integrated.loc[
        integrated["valid_h1y_cost"],
        "utility_per_h1_resource_hour",
    ] = (
        integrated.loc[
            integrated["valid_h1y_cost"],
            "photometric_utility_score",
        ]
        / integrated.loc[
            integrated["valid_h1y_cost"],
            "h1y_resource_hours_eff50",
        ]
    )

    integrated = integrated.sort_values(
        [
            "valid_h1y_cost",
            "photometric_utility_score",
            "toi",
        ],
        ascending=[False, False, True],
    ).reset_index(drop=True)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    integrated.to_csv(OUTPUT_FILE, index=False)

    matched = int(integrated["cost_match_found"].sum())
    eligible = int(
        integrated["eligible_coverage_cost"]
        .fillna(False)
        .sum()
    )
    valid_h1_cost = int(
        integrated["valid_h1y_cost"].sum()
    )

    print(f"Created: {OUTPUT_FILE}")
    print(f"Rows: {len(integrated)}")
    print(f"Matched TOI: {matched}")
    print(f"Unmatched TOI: {len(integrated) - matched}")
    print(f"Eligible coverage/cost: {eligible}")
    print(f"Valid H1 resource costs: {valid_h1_cost}")

    print("\nH1 resource cost summary:")
    print(
        valid_costs.describe(
            percentiles=[0.25, 0.50, 0.75, 0.95]
        ).round(4).to_string()
    )


if __name__ == "__main__":
    main()