"""Compare the budget optimizer with simple rankings that ignore cost.

Every strategy uses the same population (candidates with a valid H1 cost),
the same normalized utility, the same budgets and the same filling rule:
walk the ordered list and add each candidate that still fits the remaining
budget. Only the ordering criterion changes:

- optimizer:     normalized utility per resource hour (descending)
- depth:         transit depth (descending)
- brightness:    TESS magnitude (ascending = brighter first)
- utility:       normalized utility without cost (descending)

Ties are broken by lower resource cost and then by TOI identifier, so the
selection is deterministic.

Outputs:
- results/tables/baseline_comparison.csv
- results/tables/baseline_selections.csv  (cumulative curves for Figure 3)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data/processed/integrated_candidates.csv"
SUMMARY_FILE = ROOT / "results/tables/baseline_comparison.csv"
SELECTIONS_FILE = ROOT / "results/tables/baseline_selections.csv"

COST_H1 = "h1y_resource_hours_eff50"
COST_H5 = "h5y_resource_hours_eff50"
COVERAGE_H5 = "h5y_coverage_hours_base"
SCORE = "photometric_utility_score"
BUDGETS = (500.0, 1000.0, 2000.0)
ONE_NIGHT_HOURS = 8.0

STRATEGIES = {
    "optimizador": ("Optimizador", ["utility_per_resource_hour", "normalized_utility"], [False, False]),
    "mayor_profundidad": ("Mayor profundidad", ["transit_depth_ppm"], [False]),
    "mayor_brillo": ("Mayor brillo", ["st_tmag"], [True]),
    "mayor_utilidad": ("Mayor utilidad, sin costo", ["normalized_utility"], [False]),
}


def load_eligible(path: Path = INPUT_FILE) -> pd.DataFrame:
    """Return cost-eligible candidates with normalized utility and efficiency."""
    data = pd.read_csv(path)
    eligible = data.loc[data["valid_h1y_cost"].eq(True)].copy()
    eligible = eligible.loc[
        np.isfinite(eligible[SCORE]) & np.isfinite(eligible[COST_H1]) & eligible[COST_H1].gt(0)
    ].copy()
    score = eligible[SCORE]
    span = score.max() - score.min()
    if span <= 0:
        raise ValueError("Utility has no positive variation.")
    eligible["normalized_utility"] = (score - score.min()) / span
    eligible["utility_per_resource_hour"] = eligible["normalized_utility"] / eligible[COST_H1]
    return eligible


def order_candidates(eligible: pd.DataFrame, strategy: str) -> pd.DataFrame:
    """Sort candidates by a strategy, breaking ties by cost and TOI."""
    _, keys, ascending = STRATEGIES[strategy]
    return eligible.sort_values(keys + [COST_H1, "toi"], ascending=ascending + [True, True])


def fill_budget(ordered: pd.DataFrame, budget: float) -> pd.DataFrame:
    """Add every candidate that still fits the remaining budget."""
    if budget <= 0:
        raise ValueError("Budget must be positive.")
    selected, used = [], 0.0
    for index, cost in zip(ordered.index, ordered[COST_H1]):
        if used + cost <= budget + 1e-9:
            selected.append(index)
            used += cost
    result = ordered.loc[selected].copy()
    result["selection_order"] = range(1, len(result) + 1)
    result["cumulative_resource_hours"] = result[COST_H1].cumsum()
    result["cumulative_normalized_utility"] = result["normalized_utility"].cumsum()
    return result


def summarize(selection: pd.DataFrame, strategy: str, budget: float) -> dict:
    hours_1y = selection[COST_H1].sum()
    hours_5y = selection[COST_H5].sum()
    return {
        "budget_hours": budget,
        "strategy": strategy,
        "strategy_label": STRATEGIES[strategy][0],
        "selected_candidates": len(selection),
        "total_normalized_utility": selection["normalized_utility"].sum(),
        "hours_1y": hours_1y,
        "hours_5y": hours_5y,
        "overcost_5y_percent": 100.0 * (hours_5y / hours_1y - 1.0),
        "infeasible_5y_percent": 100.0 * selection[COVERAGE_H5].gt(ONE_NIGHT_HOURS).mean(),
        "minimum_efficiency": selection["utility_per_resource_hour"].min(),
    }


def main() -> None:
    eligible = load_eligible()
    rows, curves = [], []
    for budget in BUDGETS:
        for strategy in STRATEGIES:
            selection = fill_budget(order_candidates(eligible, strategy), budget)
            rows.append(summarize(selection, strategy, budget))
            selection = selection.assign(budget_hours=budget, strategy=strategy)
            curves.append(selection[[
                "budget_hours", "strategy", "selection_order", "toi",
                COST_H1, "normalized_utility",
                "cumulative_resource_hours", "cumulative_normalized_utility",
            ]])

    summary = pd.DataFrame(rows)
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(SUMMARY_FILE, index=False)
    pd.concat(curves, ignore_index=True).to_csv(SELECTIONS_FILE, index=False)

    print(f"Created: {SUMMARY_FILE.relative_to(ROOT)}")
    print(f"Created: {SELECTIONS_FILE.relative_to(ROOT)}")
    print(summary.drop(columns=["strategy"]).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
