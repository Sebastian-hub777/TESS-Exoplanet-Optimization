"""Modelo no destructivo de costo temporal de cobertura para candidatos TOI.

Lee la cohorte de efemerides y el escenario instrumental JSON. Calcula horas
solicitadas para cubrir duracion, ventana temporal, lineas base y setup.
No representa detectabilidad, visibilidad, utilidad ni prioridad final.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HORIZONS = (1, 3, 5)
SIGMA_MULTIPLIERS = (1.0, 2.0, 3.0)
BASELINES_PER_SIDE_H = (0.5, 1.0, 1.5)
SETUP_H = (0.10, 0.25, 0.50)
EFFICIENCIES = (0.5, 0.7, 0.9)
COST_BINS = ((4, "le_4h"), (8, "gt4_le8h"), (12, "gt8_le12h"), (24, "gt12_le24h"), (math.inf, "gt24h"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def number(value: str | None) -> float | None:
    if value is None or not value.strip():
        return None
    try:
        x = float(value)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def classify(hours: float) -> str:
    for upper, label in COST_BINS:
        if hours <= upper:
            return label
    raise AssertionError("unreachable")


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return math.nan
    position = (len(ordered) - 1) * q
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    return ordered[low] * (high - position) + ordered[high] * (position - low)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    cohort_path = root / "data/processed/toi_ephemeris_cohort.csv"
    config_path = root / "config/instrument_lco_1m_sinistro_reference.json"
    if not cohort_path.exists():
        raise FileNotFoundError(cohort_path)
    if not config_path.exists():
        raise FileNotFoundError(config_path)

    config = json.loads(config_path.read_text(encoding="utf-8"))
    assumptions = config["analysis_assumptions_not_official_specs"]
    base_k = float(assumptions["timing_window_sigma_multiplier"])
    base_before = float(assumptions["baseline_before_transit_hours"])
    base_after = float(assumptions["baseline_after_transit_hours"])
    base_setup = float(assumptions["acquisition_and_setup_hours"])

    with cohort_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 8175:
        raise RuntimeError(f"Se esperaban 8175 filas; se leyeron {len(rows)}")

    output_rows: list[dict] = []
    reasons = Counter()
    eligible_cost = 0

    for row in rows:
        duration = number(row.get("pl_trandurh"))
        ephemeris_ok = row.get("eligible_ephemeris") == "1"
        row_reasons = []
        if not ephemeris_ok:
            row_reasons.append("ineligible_ephemeris")
        if duration is None:
            row_reasons.append("missing_duration")
        elif duration <= 0:
            row_reasons.append("nonpositive_duration")
        cost_ok = not row_reasons
        if cost_ok:
            eligible_cost += 1
        else:
            reasons.update(row_reasons)

        out = dict(row)
        out["eligible_coverage_cost"] = int(cost_ok)
        out["coverage_cost_exclusion_reason"] = ";".join(row_reasons)
        out["duration_hours_used"] = duration if duration is not None else ""

        for years in HORIZONS:
            sigma_h = number(row.get(f"h{years}y_sigma_hours_rho_p0.0"))
            if not cost_ok or sigma_h is None or sigma_h < 0:
                if cost_ok:
                    reasons["missing_or_negative_sigma_midtime"] += 1
                    out["eligible_coverage_cost"] = 0
                    if not out["coverage_cost_exclusion_reason"]:
                        out["coverage_cost_exclusion_reason"] = "missing_or_negative_sigma_midtime"
                for k in SIGMA_MULTIPLIERS:
                    out[f"h{years}y_coverage_hours_k{int(k)}"] = ""
                out[f"h{years}y_coverage_hours_base"] = ""
                out[f"h{years}y_coverage_bin_base"] = ""
                for efficiency in EFFICIENCIES:
                    out[f"h{years}y_resource_hours_eff{int(efficiency*100)}"] = ""
                continue

            for k in SIGMA_MULTIPLIERS:
                coverage = duration + 2 * k * sigma_h + base_before + base_after + base_setup
                if coverage <= 0 or not math.isfinite(coverage):
                    raise RuntimeError("Costo de cobertura invalido")
                out[f"h{years}y_coverage_hours_k{int(k)}"] = coverage
            base_coverage = duration + 2 * base_k * sigma_h + base_before + base_after + base_setup
            out[f"h{years}y_coverage_hours_base"] = base_coverage
            out[f"h{years}y_coverage_bin_base"] = classify(base_coverage)
            for efficiency in EFFICIENCIES:
                out[f"h{years}y_resource_hours_eff{int(efficiency*100)}"] = base_coverage / efficiency
        output_rows.append(out)

    output_path = root / "data/processed/toi_observational_cost.csv"
    write_csv(output_path, output_rows)

    valid = [row for row in output_rows if row["eligible_coverage_cost"] == 1]
    summaries = []
    flags = []
    for years in HORIZONS:
        values = [float(row[f"h{years}y_coverage_hours_base"]) for row in valid]
        bins = Counter(row[f"h{years}y_coverage_bin_base"] for row in valid)
        summaries.append({
            "horizon_years": years,
            "eligible": len(values),
            "coverage_hours_min": min(values),
            "coverage_hours_median": percentile(values, 0.5),
            "coverage_hours_p90": percentile(values, 0.9),
            "coverage_hours_p95": percentile(values, 0.95),
            "coverage_hours_max": max(values),
            **{f"count_{label}": bins.get(label, 0) for _, label in COST_BINS},
        })
        for row in valid:
            flags.append({
                "toi": row.get("toi", ""),
                "tid": row.get("tid", ""),
                "horizon_years": years,
                "coverage_hours_base": row[f"h{years}y_coverage_hours_base"],
                "coverage_bin_base": row[f"h{years}y_coverage_bin_base"],
                "note": "coverage_duration_only_not_observability",
            })
    write_csv(root / "results/tables/coverage_cost_summary.csv", summaries)
    write_csv(root / "results/tables/coverage_feasibility_flags.csv", flags)

    sensitivity = []
    for years in HORIZONS:
        for k in SIGMA_MULTIPLIERS:
            for baseline in BASELINES_PER_SIDE_H:
                for setup in SETUP_H:
                    vals = []
                    for row in valid:
                        duration = float(row["duration_hours_used"])
                        sigma_h = float(row[f"h{years}y_sigma_hours_rho_p0.0"])
                        vals.append(duration + 2*k*sigma_h + 2*baseline + setup)
                    sensitivity.append({
                        "horizon_years": years,
                        "sigma_multiplier": k,
                        "baseline_each_side_hours": baseline,
                        "setup_hours": setup,
                        "eligible": len(vals),
                        "median_coverage_hours": percentile(vals, 0.5),
                        "p95_coverage_hours": percentile(vals, 0.95),
                        "fraction_le_8h": sum(v <= 8 for v in vals) / len(vals),
                        "fraction_le_12h": sum(v <= 12 for v in vals) / len(vals),
                        "fraction_gt_24h": sum(v > 24 for v in vals) / len(vals),
                    })
    write_csv(root / "results/tables/coverage_sensitivity_summary.csv", sensitivity)
    write_csv(root / "results/tables/coverage_exclusion_reasons.csv",
              [{"reason": k, "count": v} for k, v in sorted(reasons.items())],
              ["reason", "count"])

    generated = datetime.now(timezone.utc).isoformat()
    report = [
        "# Observational coverage-cost report", "",
        f"- Generated UTC: `{generated}`",
        f"- Scenario: `{config['scenario_id']}`",
        f"- Source rows: **{len(rows)}**",
        f"- Cost-eligible rows: **{len(valid)}**",
        f"- Excluded rows: **{len(rows)-len(valid)}**", "",
        "## Base equation", "",
        "`C = duration + 2*k*sigma_midtime + baseline_before + baseline_after + setup`", "",
        f"Base assumptions: k={base_k:g}, baselines={base_before:g}+{base_after:g} h, setup={base_setup:g} h, rho=0 ephemeris scenario.", "",
        "## Results", "",
    ]
    for item in summaries:
        report.append(
            f"- {item['horizon_years']} y: median={item['coverage_hours_median']:.4g} h; "
            f"p95={item['coverage_hours_p95']:.4g} h; max={item['coverage_hours_max']:.4g} h; "
            f"<=8 h={item['count_le_4h']+item['count_gt4_le8h']}."
        )
    report += [
        "", "## Interpretation constraint", "",
        "This is a continuous coverage-time requirement, not detectability, astronomical visibility, scheduling feasibility, scientific utility, or final priority.",
        "Weather efficiency resource hours are scenario adjustments, not additional physical transit duration.",
    ]
    (root / "results/reports/observational_cost_report.md").write_text("\n".join(report)+"\n", encoding="utf-8")

    manifest = {
        "generated_at_utc": generated,
        "scenario_id": config["scenario_id"],
        "cohort_file": cohort_path.relative_to(root).as_posix(),
        "cohort_sha256": sha256(cohort_path),
        "config_file": config_path.relative_to(root).as_posix(),
        "config_sha256": sha256(config_path),
        "source_rows": len(rows),
        "eligible_rows": len(valid),
        "excluded_rows": len(rows)-len(valid),
        "horizons_years": HORIZONS,
        "rho_reference": 0.0,
        "sigma_multipliers": SIGMA_MULTIPLIERS,
        "baseline_each_side_hours": BASELINES_PER_SIDE_H,
        "setup_hours": SETUP_H,
        "weather_efficiencies": EFFICIENCIES,
        "python": platform.python_version(),
        "interpretation": "coverage_time_only_not_detectability_or_priority",
    }
    (root / "results/reports/observational_cost_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "source_rows": len(rows),
        "eligible_rows": len(valid),
        "excluded_rows": len(rows)-len(valid),
        "output": output_path.relative_to(root).as_posix(),
        "summary": "results/tables/coverage_cost_summary.csv",
        "report": "results/reports/observational_cost_report.md",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
