"""Pruebas de integridad y matematicas para la cohorte de efemerides TOI."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COHORT = ROOT / "data/processed/toi_ephemeris_cohort.csv"
RUN_MANIFEST = ROOT / "results/reports/ephemeris_run_manifest.json"
PARAMETER_AUDIT = ROOT / "results/tables/ephemeris_parameter_audit.csv"
HORIZONS = (1, 3, 5)
RHOS = (-0.9, -0.5, 0.0, 0.5, 0.9)
EXPECTED_BOUNDARY = {1: 55, 3: 71, 5: 61}


def rho_label(rho: float) -> str:
    return f"m{abs(rho):.1f}" if rho < 0 else f"p{rho:.1f}"


@pytest.fixture(scope="module")
def rows():
    assert COHORT.exists(), f"No existe {COHORT}"
    with COHORT.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@pytest.fixture(scope="module")
def manifest():
    assert RUN_MANIFEST.exists(), f"No existe {RUN_MANIFEST}"
    return json.loads(RUN_MANIFEST.read_text(encoding="utf-8"))


def eligible(rows):
    return [row for row in rows if row["eligible_ephemeris"] == "1"]


def test_manifest_and_row_accounting(rows, manifest):
    assert manifest["source_rows"] == 8175
    assert manifest["eligible_rows"] == 8038
    assert manifest["excluded_rows"] == 137
    assert manifest["eligible_rows"] + manifest["excluded_rows"] == manifest["source_rows"]
    assert len(rows) == manifest["source_rows"]
    assert len(eligible(rows)) == manifest["eligible_rows"]


def test_eligible_parameters_are_positive(rows):
    for row in eligible(rows):
        assert float(row["period_days"]) > 0
        assert math.isfinite(float(row["epoch_bjd"]))
        assert float(row["sigma_period_days"]) > 0
        assert float(row["sigma_epoch_days"]) > 0


def test_excluded_rows_have_reasons(rows):
    excluded = [row for row in rows if row["eligible_ephemeris"] == "0"]
    assert len(excluded) == 137
    assert all(row["exclusion_reason"].strip() for row in excluded)


@pytest.mark.parametrize("years", HORIZONS)
def test_cycles_and_predicted_transits(rows, years):
    prefix = f"h{years}y"
    for row in eligible(rows):
        cycles_text = row[f"{prefix}_cycles"]
        cycles = int(cycles_text)
        assert cycles >= 0
        assert str(cycles) == cycles_text
        target = float(row[f"{prefix}_target_jd_tdb"])
        predicted = float(row[f"{prefix}_predicted_transit_bjd"])
        period = float(row["period_days"])
        epoch = float(row["epoch_bjd"])
        assert predicted + 1e-10 >= target
        assert math.isclose(predicted, epoch + cycles * period, rel_tol=1e-12, abs_tol=1e-9)
        assert 0 <= predicted - target < period + 1e-9


@pytest.mark.parametrize("years", HORIZONS)
@pytest.mark.parametrize("rho", RHOS)
def test_uncertainty_formula(rows, years, rho):
    prefix = f"h{years}y"
    label = rho_label(rho)
    for row in eligible(rows):
        cycles = int(row[f"{prefix}_cycles"])
        sigma_p = float(row["sigma_period_days"])
        sigma_t0 = float(row["sigma_epoch_days"])
        variance = sigma_t0**2 + (cycles * sigma_p)**2 + 2 * cycles * rho * sigma_t0 * sigma_p
        assert variance >= -1e-15
        expected_days = math.sqrt(max(variance, 0.0))
        observed_days = float(row[f"{prefix}_sigma_days_rho_{label}"])
        observed_hours = float(row[f"{prefix}_sigma_hours_rho_{label}"])
        assert math.isfinite(observed_days) and observed_days >= 0
        assert math.isclose(observed_days, expected_days, rel_tol=1e-12, abs_tol=1e-12)
        assert math.isclose(observed_hours, observed_days * 24.0, rel_tol=1e-12, abs_tol=1e-12)


def test_rho_zero_uncertainty_is_nondecreasing(rows):
    for row in eligible(rows):
        values = [float(row[f"h{years}y_sigma_days_rho_p0.0"]) for years in HORIZONS]
        assert values[0] <= values[1] + 1e-15
        assert values[1] <= values[2] + 1e-15


@pytest.mark.parametrize("years", HORIZONS)
def test_boundary_flags(rows, years):
    observed = sum(int(row[f"h{years}y_boundary_sensitive"]) for row in eligible(rows))
    assert observed == EXPECTED_BOUNDARY[years]


def test_boundary_total_matches_audit(rows):
    total = sum(
        int(row[f"h{years}y_boundary_sensitive"])
        for row in eligible(rows)
        for years in HORIZONS
    )
    assert total == 187
    with PARAMETER_AUDIT.open(encoding="utf-8-sig", newline="") as stream:
        audit = {row["metric"]: int(row["value"]) for row in csv.DictReader(stream)}
    assert audit["boundary_flags_all_horizons"] == total


def test_disposition_is_not_required_for_eligibility(rows):
    # A missing disposition must not exclude a row if ephemeris data are valid.
    missing_disposition = [row for row in rows if not row.get("tfopwg_disp", "").strip()]
    assert missing_disposition, "Expected at least one row without disposition"
    for row in missing_disposition:
        if all(row.get(name, "").strip() for name in ("period_days", "epoch_bjd", "sigma_period_days", "sigma_epoch_days")):
            assert row["eligible_ephemeris"] == "1"
