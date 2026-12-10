"""Sensitivity of ephemeris cost and portfolios to rho and eta.

rho: unknown correlation between period and epoch (-0.9 ... +0.9).
eta: weather/sky-availability efficiency (0.5, 0.7, 0.9).

Outputs:
- results/tables/rho_sensitivity_summary.csv
    median and P95 sigma of the predicted transit time and the share of
    candidates whose base coverage fits in one 8-hour night, per horizon.
- results/tables/portfolio_rho_eta_sensitivity.csv
    optimizer portfolios rebuilt with the coverage cost recomputed for each
    rho (eta = 0.5) and for each eta (rho = 0), compared with the base case.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

try:
    from compare_baselines import COST_H1, fill_budget, load_eligible
except ModuleNotFoundError:  # imported as src.sensitivity_rho_eta
    from src.compare_baselines import COST_H1, fill_budget, load_eligible


ROOT = Path(__file__).resolve().parents[1]
COST_FILE = ROOT / "data/processed/toi_observational_cost.csv"
CONFIG_FILE = ROOT / "config/instrument_lco_1m_sinistro_reference.json"
RHO_FILE = ROOT / "results/tables/rho_sensitivity_summary.csv"
PORTFOLIO_FILE = ROOT / "results/tables/portfolio_rho_eta_sensitivity.csv"

RHO_LABELS = {-0.9: "m0.9", -0.5: "m0.5", 0.0: "p0.0", 0.5: "p0.5", 0.9: "p0.9"}
HORIZONS = (1, 3, 5)
ETAS = (0.5, 0.7, 0.9)
BUDGETS = (500.0, 1000.0, 2000.0)
ONE_NIGHT_HOURS = 8.0


def coverage_hours(duration, sigma_hours, assumptions) -> pd.Series:
    """Ec. (10): duration + 2 k sigma + baselines + setup."""
    return (
        duration
        + 2.0 * float(assumptions["timing_window_sigma_multiplier"]) * sigma_hours
        + float(assumptions["baseline_before_transit_hours"])
        + float(assumptions["baseline_after_transit_hours"])
        + float(assumptions["acquisition_and_setup_hours"])
    )


def portfolio(eligible: pd.DataFrame, cost: pd.Series, budget: float) -> pd.DataFrame:
    """Greedy optimizer with an alternative cost column."""
    data = eligible.assign(**{COST_H1: cost})
    data["utility_per_resource_hour"] = data["normalized_utility"] / data[COST_H1]
    ordered = data.sort_values(
        ["utility_per_resource_hour", "normalized_utility", COST_H1, "toi"],
        ascending=[False, False, True, True],
    )
    return fill_budget(ordered, budget)


def main() -> None:
    assumptions = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))["analysis_assumptions_not_official_specs"]
    costs = pd.read_csv(COST_FILE)
    valid = costs.loc[costs["eligible_coverage_cost"].eq(1)].copy()

    rho_rows = []
    for years in HORIZONS:
        for rho, label in RHO_LABELS.items():
            sigma = valid[f"h{years}y_sigma_hours_rho_{label}"]
            coverage = coverage_hours(valid["duration_hours_used"], sigma, assumptions)
            rho_rows.append({
                "horizon_years": years,
                "rho": rho,
                "eligible": len(valid),
                "sigma_hours_median": sigma.median(),
                "sigma_hours_p95": sigma.quantile(0.95),
                "fraction_le_8h_percent": 100.0 * coverage.le(ONE_NIGHT_HOURS).mean(),
            })
    rho_summary = pd.DataFrame(rho_rows)

    eligible = load_eligible()
    merged = eligible.merge(
        valid[["toi"] + [f"h{y}y_sigma_hours_rho_{l}" for y in (1, 5) for l in RHO_LABELS.values()]],
        on="toi", how="left", validate="one_to_one",
    )
    base = {b: set(portfolio(merged, merged[COST_H1], b)["toi"]) for b in BUDGETS}

    rows = []
    scenarios = [("rho", rho, 0.5) for rho in RHO_LABELS] + [("eta", 0.0, eta) for eta in ETAS if eta != 0.5]
    for kind, rho, eta in scenarios:
        label = RHO_LABELS[rho]
        cov1 = coverage_hours(merged["duration_hours_used"], merged[f"h1y_sigma_hours_rho_{label}"], assumptions)
        cov5 = coverage_hours(merged["duration_hours_used"], merged[f"h5y_sigma_hours_rho_{label}"], assumptions)
        cost = cov1 / eta
        for budget in BUDGETS:
            sel = portfolio(merged, cost, budget)
            idx = sel.index
            rows.append({
                "parameter": kind,
                "rho": rho,
                "eta": eta,
                "budget_hours": budget,
                "selected_candidates": len(sel),
                "total_normalized_utility": sel["normalized_utility"].sum(),
                "used_hours": sel[COST_H1].sum(),
                "shared_with_base_portfolio": len(set(sel["toi"]) & base[budget]),
                "infeasible_5y_percent": 100.0 * cov5.loc[idx].gt(ONE_NIGHT_HOURS).mean(),
            })
    portfolios = pd.DataFrame(rows)

    RHO_FILE.parent.mkdir(parents=True, exist_ok=True)
    rho_summary.to_csv(RHO_FILE, index=False)
    portfolios.to_csv(PORTFOLIO_FILE, index=False)
    print(f"Created: {RHO_FILE.relative_to(ROOT)}")
    print(f"Created: {PORTFOLIO_FILE.relative_to(ROOT)}")
    print(rho_summary.round(3).to_string(index=False))
    print(portfolios.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
