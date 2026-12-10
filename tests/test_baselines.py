"""Tests for the baseline comparison, the photometric dataset builder and
the rho/eta sensitivity outputs."""

from pathlib import Path

import pandas as pd
import pytest

from src.build_photometric_dataset import build_photometric_table
from src.compare_baselines import STRATEGIES, fill_budget, load_eligible, order_candidates


ROOT = Path(__file__).resolve().parents[1]
BUDGETS = (500.0, 1000.0, 2000.0)


@pytest.fixture(scope="module")
def eligible():
    return load_eligible(ROOT / "data/processed/integrated_candidates.csv")


def test_normalized_utility_bounds(eligible):
    assert len(eligible) == 8034
    assert eligible["normalized_utility"].min() == pytest.approx(0.0)
    assert eligible["normalized_utility"].max() == pytest.approx(1.0)


def test_extreme_depths_do_not_set_normalization(eligible):
    extremes = eligible.loc[eligible["depth_extreme_flag"].eq(True), "normalized_utility"]
    assert len(extremes) == 2
    assert extremes.between(0.0, 1.0, inclusive="neither").all()


@pytest.mark.parametrize("strategy", list(STRATEGIES))
@pytest.mark.parametrize("budget", BUDGETS)
def test_every_strategy_respects_budget(eligible, strategy, budget):
    selection = fill_budget(order_candidates(eligible, strategy), budget)
    assert selection["h1y_resource_hours_eff50"].sum() <= budget + 1e-9
    assert selection["toi"].is_unique


@pytest.mark.parametrize("budget", BUDGETS)
def test_optimizer_matches_budget_summary(eligible, budget):
    summary = pd.read_csv(ROOT / "results/budget_summary.csv").set_index("budget_hours")
    selection = fill_budget(order_candidates(eligible, "optimizador"), budget)
    assert len(selection) == summary.loc[budget, "selected_candidates"]
    assert selection["normalized_utility"].sum() == pytest.approx(summary.loc[budget, "total_normalized_utility"])


@pytest.mark.parametrize("budget", BUDGETS)
def test_optimizer_beats_every_simple_ranking(eligible, budget):
    utility = {
        name: fill_budget(order_candidates(eligible, name), budget)["normalized_utility"].sum()
        for name in STRATEGIES
    }
    best_simple = max(v for k, v in utility.items() if k != "optimizador")
    assert utility["optimizador"] > best_simple


def test_photometric_builder_flags_without_removing():
    raw = pd.DataFrame({
        "toi": [1.01, 2.01], "toidisplay": ["TOI-1.01", "TOI-2.01"], "toipfx": [1, 2],
        "ctoi_alias": [10.01, 20.01], "st_tmag": [9.0, 16.0], "st_tmagerr1": [0.01, 0.01],
        "st_tmagerr2": [-0.01, -0.01], "pl_trandep": [1000.0, 600000.0],
        "pl_trandeperr1": [10.0, 10.0], "pl_trandeperr2": [-10.0, -10.0],
        "pl_trandepsymerr": [1, 1], "pl_trandeplim": [0, 0],
    })
    table = build_photometric_table(raw)
    assert len(table) == 2
    assert table["depth_extreme_flag"].tolist() == [False, True]
    assert table["transit_depth_fraction"].iloc[0] == pytest.approx(0.001)


def test_rho_sensitivity_is_monotonic():
    path = ROOT / "results/tables/rho_sensitivity_summary.csv"
    if not path.exists():
        pytest.skip("Run src/sensitivity_rho_eta.py first.")
    summary = pd.read_csv(path)
    for _, group in summary.groupby("horizon_years"):
        ordered = group.sort_values("rho")
        assert ordered["sigma_hours_median"].is_monotonic_increasing
        assert ordered["fraction_le_8h_percent"].is_monotonic_decreasing
