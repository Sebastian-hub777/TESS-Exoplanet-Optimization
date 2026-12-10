"""Pruebas matematicas y de integridad del modelo de costo de cobertura."""
from __future__ import annotations
import csv, json, math
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
COST = ROOT / "data/processed/toi_observational_cost.csv"
SUMMARY = ROOT / "results/tables/coverage_cost_summary.csv"
SENSITIVITY = ROOT / "results/tables/coverage_sensitivity_summary.csv"
EXCLUSIONS = ROOT / "results/tables/coverage_exclusion_reasons.csv"
MANIFEST = ROOT / "results/reports/observational_cost_manifest.json"
CONFIG = ROOT / "config/instrument_lco_1m_sinistro_reference.json"
HORIZONS = (1, 3, 5)
EXPECTED_BINS = {1:(441,4363,1252,610,1368),3:(336,4090,1429,629,1550),5:(263,3802,1614,671,1684)}


def read_csv(path):
    assert path.exists(), f"No existe {path}"
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

@pytest.fixture(scope="module")
def rows(): return read_csv(COST)
@pytest.fixture(scope="module")
def valid(rows): return [r for r in rows if r["eligible_coverage_cost"] == "1"]
@pytest.fixture(scope="module")
def manifest(): return json.loads(MANIFEST.read_text(encoding="utf-8"))
@pytest.fixture(scope="module")
def config(): return json.loads(CONFIG.read_text(encoding="utf-8"))


def test_accounting(rows, valid, manifest):
    assert len(rows) == 8175 == manifest["source_rows"]
    assert len(valid) == 8034 == manifest["eligible_rows"]
    assert manifest["excluded_rows"] == 141
    assert manifest["eligible_rows"] + manifest["excluded_rows"] == manifest["source_rows"]


def test_exclusion_counts_and_reasons(rows):
    counts = {r["reason"]: int(r["count"]) for r in read_csv(EXCLUSIONS)}
    assert counts == {"ineligible_ephemeris":137, "missing_duration":4}
    excluded = [r for r in rows if r["eligible_coverage_cost"] == "0"]
    assert len(excluded) == 141
    assert all(r["coverage_cost_exclusion_reason"].strip() for r in excluded)

@pytest.mark.parametrize("years", HORIZONS)
def test_base_equation(rows, valid, config, years):
    a = config["analysis_assumptions_not_official_specs"]
    k=float(a["timing_window_sigma_multiplier"]); pre=float(a["baseline_before_transit_hours"])
    post=float(a["baseline_after_transit_hours"]); setup=float(a["acquisition_and_setup_hours"])
    for r in valid:
        d=float(r["duration_hours_used"]); s=float(r[f"h{years}y_sigma_hours_rho_p0.0"])
        expected=d+2*k*s+pre+post+setup
        observed=float(r[f"h{years}y_coverage_hours_base"])
        assert math.isfinite(observed) and observed > 0
        assert math.isclose(observed, expected, rel_tol=1e-12, abs_tol=1e-12)
        assert math.isclose(observed, float(r[f"h{years}y_coverage_hours_k3"]), rel_tol=1e-12, abs_tol=1e-12)

@pytest.mark.parametrize("years", HORIZONS)
def test_k_monotonicity(valid, years):
    for r in valid:
        vals=[float(r[f"h{years}y_coverage_hours_k{k}"]) for k in (1,2,3)]
        assert vals[0] <= vals[1] <= vals[2]

@pytest.mark.parametrize("years", HORIZONS)
def test_efficiency_resource_hours(valid, years):
    for r in valid:
        base=float(r[f"h{years}y_coverage_hours_base"])
        for e in (50,70,90):
            observed=float(r[f"h{years}y_resource_hours_eff{e}"])
            assert math.isclose(observed, base/(e/100), rel_tol=1e-12, abs_tol=1e-12)
        assert float(r[f"h{years}y_resource_hours_eff50"]) >= float(r[f"h{years}y_resource_hours_eff70"]) >= float(r[f"h{years}y_resource_hours_eff90"])


def test_horizon_cost_nondecreasing(valid):
    for r in valid:
        vals=[float(r[f"h{y}y_coverage_hours_base"]) for y in HORIZONS]
        assert vals[0] <= vals[1] + 1e-12 <= vals[2] + 2e-12


def test_summary_bins_and_totals():
    rows=read_csv(SUMMARY); assert len(rows)==3
    for r in rows:
        y=int(r["horizon_years"]); observed=tuple(int(r[k]) for k in ("count_le_4h","count_gt4_le8h","count_gt8_le12h","count_gt12_le24h","count_gt24h"))
        assert observed == EXPECTED_BINS[y]
        assert sum(observed) == 8034 == int(r["eligible"])
        assert float(r["coverage_hours_min"]) > 0
        assert float(r["coverage_hours_min"]) <= float(r["coverage_hours_median"]) <= float(r["coverage_hours_p90"]) <= float(r["coverage_hours_p95"]) <= float(r["coverage_hours_max"])


def test_sensitivity_grid_and_base_rows():
    rows=read_csv(SENSITIVITY); assert len(rows)==81
    keys={(r["horizon_years"],r["sigma_multiplier"],r["baseline_each_side_hours"],r["setup_hours"]) for r in rows}
    assert len(keys)==81
    base=[r for r in rows if r["sigma_multiplier"]=="3.0" and r["baseline_each_side_hours"]=="1.0" and r["setup_hours"]=="0.25"]
    assert len(base)==3
    assert all(int(r["eligible"])==8034 for r in base)
    for r in rows:
        for col in ("fraction_le_8h","fraction_le_12h","fraction_gt_24h"):
            assert 0 <= float(r[col]) <= 1


def test_interpretation_is_not_priority(manifest):
    assert manifest["interpretation"] == "coverage_time_only_not_detectability_or_priority"
    assert manifest["rho_reference"] == 0.0
