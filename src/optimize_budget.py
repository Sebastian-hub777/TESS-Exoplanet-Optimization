"""Select TOI candidates under observational-resource budgets."""

from pathlib import Path

import numpy as np
import pandas as pd


INPUT_FILE = Path("data/processed/integrated_candidates.csv")
OUTPUT_FILE = Path("results/prioritized_candidates.csv")
SUMMARY_FILE = Path("results/budget_summary.csv")

COST_COLUMN = "h1y_resource_hours_eff50"
SCORE_COLUMN = "photometric_utility_score"
BUDGETS = (500.0, 1000.0, 2000.0)


def minmax_scale(series: pd.Series) -> pd.Series:
    """Scale a finite numeric series to the interval [0, 1]."""
    numeric = pd.to_numeric(series, errors="coerce")

    if numeric.empty or not np.isfinite(numeric.to_numpy()).all():
        raise ValueError("Utility contains non-finite values.")

    minimum = numeric.min()
    maximum = numeric.max()
    span = maximum - minimum

    if span <= 0:
        raise ValueError("Utility has no positive variation.")

    return (numeric - minimum) / span



def select_greedy(
    candidates: pd.DataFrame,
    budget: float,
) -> pd.DataFrame:
    """Select candidates by normalized utility per resource hour."""
    if budget <= 0:
        raise ValueError("Budget must be positive.")

    ordered = candidates.sort_values(
        [
            "utility_per_resource_hour",
            "normalized_utility",
            COST_COLUMN,
            "toi",
        ],
        ascending=[False, False, True, True],
    ).copy()

    selected_rows = []
    used_hours = 0.0

    for index, row in ordered.iterrows():
        cost = float(row[COST_COLUMN])

        if used_hours + cost <= budget + 1e-9:
            selected_rows.append(index)
            used_hours += cost

    selected = ordered.loc[selected_rows].copy()
    selected["budget_hours"] = budget
    selected["selection_order"] = range(
        1,
        len(selected) + 1,
    )
    selected["cumulative_resource_hours"] = selected[
        COST_COLUMN
    ].cumsum()
    selected["cumulative_normalized_utility"] = selected[
        "normalized_utility"
    ].cumsum()

    return selected


def main() -> None:
    data = pd.read_csv(INPUT_FILE)

    required = {
        "toi",
        SCORE_COLUMN,
        COST_COLUMN,
        "valid_h1y_cost",
    }
    missing = required.difference(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    eligible = data.loc[
        data["valid_h1y_cost"].eq(True)
    ].copy()

    eligible = eligible.loc[
        eligible[SCORE_COLUMN].notna()
        & np.isfinite(eligible[SCORE_COLUMN])
        & eligible[COST_COLUMN].notna()
        & np.isfinite(eligible[COST_COLUMN])
        & eligible[COST_COLUMN].gt(0)
    ].copy()

    if eligible.empty:
        raise ValueError("No eligible candidates were found.")

    eligible["normalized_utility"] = minmax_scale(
        eligible[SCORE_COLUMN]
    )

    eligible["utility_per_resource_hour"] = (
        eligible["normalized_utility"]
        / eligible[COST_COLUMN]
    )

    selections = []
    summaries = []

    for budget in BUDGETS:
        selected = select_greedy(eligible, budget)
        selections.append(selected)

        used = selected[COST_COLUMN].sum()
        utility = selected["normalized_utility"].sum()

        summaries.append(
            {
                "budget_hours": budget,
                "selected_candidates": len(selected),
                "used_hours": used,
                "unused_hours": budget - used,
                "total_normalized_utility": utility,
                "mean_normalized_utility": (
                    selected["normalized_utility"].mean()
                ),
                "maximum_selected_cost": (
                    selected[COST_COLUMN].max()
                ),
            }
        )

    all_selections = pd.concat(
        selections,
        ignore_index=True,
    )
    summary = pd.DataFrame(summaries)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    all_selections.to_csv(OUTPUT_FILE, index=False)
    summary.to_csv(SUMMARY_FILE, index=False)

    print(f"Created: {OUTPUT_FILE}")
    print(f"Created: {SUMMARY_FILE}")
    print(f"Eligible candidates: {len(eligible)}")

    print("\nBudget summary:")
    print(summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()