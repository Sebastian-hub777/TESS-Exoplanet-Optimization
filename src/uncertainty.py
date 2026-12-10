"""Propagacion reproducible de incertidumbre de efemerides TOI.

Lee la instantanea TOI mas reciente, verifica su SHA-256, conserva todas las
filas y calcula la incertidumbre del primer transito posterior a horizontes
civiles de 1, 3 y 5 anos. rho=0 es un escenario de referencia, no una
covarianza medida.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
from collections import Counter
from datetime import datetime
from pathlib import Path

import astropy
import numpy as np
from astropy.time import Time

HORIZON_YEARS = (1, 3, 5)
RHO_VALUES = (-0.9, -0.5, 0.0, 0.5, 0.9)
BOUNDARY_TOLERANCE_DAYS = 0.01  # 14.4 min; flags scale/barycentric-edge cases.


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def newest(folder: Path, pattern: str) -> Path:
    files = sorted(folder.glob(pattern), key=lambda p: p.stat().st_mtime)
    if not files:
        raise FileNotFoundError(f"No se encontro {pattern} en {folder}")
    return files[-1]


def number(value: str | None) -> float | None:
    if value is None or not value.strip():
        return None
    try:
        result = float(value)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def sigma(err1: str | None, err2: str | None) -> float | None:
    upper, lower = number(err1), number(err2)
    if upper is None or lower is None:
        return None
    value = (abs(upper) + abs(lower)) / 2.0
    return value if value > 0 else None


def add_years(dt: datetime, years: int) -> datetime:
    try:
        return dt.replace(year=dt.year + years)
    except ValueError:  # 29 February -> 28 February
        return dt.replace(month=2, day=28, year=dt.year + years)


def rho_label(rho: float) -> str:
    return f"m{abs(rho):.1f}" if rho < 0 else f"p{rho:.1f}"


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    raw = newest(root / "data/raw/nasa_exoplanet_archive", "toi_*.csv")
    manifest_path = newest(root / "data/metadata", "toi_manifest_*.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    actual_hash = sha256(raw)
    expected_hash = manifest.get("sha256")
    if actual_hash != expected_hash:
        raise RuntimeError(f"SHA-256 no coincide: esperado={expected_hash}, actual={actual_hash}")

    reference_utc = datetime.fromisoformat(manifest["retrieved_at_utc"].replace("Z", "+00:00"))
    horizons = {}
    for years in HORIZON_YEARS:
        target = add_years(reference_utc, years)
        # Analytical target instant in TDB. This is JD_TDB, not a target-specific
        # barycentric correction; edge cases are explicitly flagged.
        horizons[years] = {
            "utc": target.isoformat(),
            "jd_tdb": float(Time(target, scale="utc").tdb.jd),
        }

    with raw.open(encoding="utf-8-sig", newline="") as stream:
        source_rows = list(csv.DictReader(stream))
    if len(source_rows) != manifest.get("rows"):
        raise RuntimeError("El numero de filas no coincide con el manifiesto")

    processed: list[dict] = []
    exclusions = Counter()
    eligible_count = 0
    boundary_flags = 0

    for row in source_rows:
        period = number(row.get("pl_orbper"))
        epoch = number(row.get("pl_tranmid"))
        sigma_period = sigma(row.get("pl_orbpererr1"), row.get("pl_orbpererr2"))
        sigma_epoch = sigma(row.get("pl_tranmiderr1"), row.get("pl_tranmiderr2"))

        reasons = []
        if period is None: reasons.append("missing_period")
        elif period <= 0: reasons.append("nonpositive_period")
        if epoch is None: reasons.append("missing_epoch")
        if sigma_period is None: reasons.append("missing_or_nonpositive_sigma_period")
        if sigma_epoch is None: reasons.append("missing_or_nonpositive_sigma_epoch")

        eligible = not reasons
        if eligible:
            eligible_count += 1
        else:
            for reason in reasons:
                exclusions[reason] += 1

        out = dict(row)
        out.update({
            "period_days": period if period is not None else "",
            "epoch_bjd": epoch if epoch is not None else "",
            "sigma_period_days": sigma_period if sigma_period is not None else "",
            "sigma_epoch_days": sigma_epoch if sigma_epoch is not None else "",
            "eligible_ephemeris": int(eligible),
            "exclusion_reason": ";".join(reasons),
        })

        for years, target in horizons.items():
            prefix = f"h{years}y"
            if not eligible:
                out.update({
                    f"{prefix}_target_jd_tdb": target["jd_tdb"],
                    f"{prefix}_cycles": "",
                    f"{prefix}_predicted_transit_bjd": "",
                    f"{prefix}_gap_after_target_days": "",
                    f"{prefix}_boundary_sensitive": "",
                })
                for rho in RHO_VALUES:
                    label = rho_label(rho)
                    out[f"{prefix}_sigma_days_rho_{label}"] = ""
                    out[f"{prefix}_sigma_hours_rho_{label}"] = ""
                out[f"{prefix}_window_3sigma_hours_rho_p0.0"] = ""
                continue

            cycles = max(0, math.ceil((target["jd_tdb"] - epoch) / period))
            predicted = epoch + cycles * period
            gap = predicted - target["jd_tdb"]
            if predicted + 1e-12 < target["jd_tdb"]:
                raise RuntimeError("Invariante violada: transito predicho anterior al horizonte")
            boundary = int(gap < BOUNDARY_TOLERANCE_DAYS or (period - gap) < BOUNDARY_TOLERANCE_DAYS)
            boundary_flags += boundary
            out.update({
                f"{prefix}_target_jd_tdb": target["jd_tdb"],
                f"{prefix}_cycles": cycles,
                f"{prefix}_predicted_transit_bjd": predicted,
                f"{prefix}_gap_after_target_days": gap,
                f"{prefix}_boundary_sensitive": boundary,
            })
            for rho in RHO_VALUES:
                variance = sigma_epoch**2 + (cycles * sigma_period)**2 + 2 * cycles * rho * sigma_epoch * sigma_period
                variance = max(variance, 0.0)
                propagated = math.sqrt(variance)
                label = rho_label(rho)
                out[f"{prefix}_sigma_days_rho_{label}"] = propagated
                out[f"{prefix}_sigma_hours_rho_{label}"] = propagated * 24.0
            out[f"{prefix}_window_3sigma_hours_rho_p0.0"] = out[f"{prefix}_sigma_hours_rho_p0.0"] * 6.0
        processed.append(out)

    processed_path = root / "data/processed/toi_ephemeris_cohort.csv"
    write_csv(processed_path, processed)

    exclusion_rows = [{"reason": key, "count": value} for key, value in sorted(exclusions.items())]
    write_csv(root / "results/tables/ephemeris_exclusion_reasons.csv", exclusion_rows, ["reason", "count"])

    summaries = []
    eligible_rows = [r for r in processed if r["eligible_ephemeris"] == 1]
    for years in HORIZON_YEARS:
        values = np.array([float(r[f"h{years}y_sigma_hours_rho_p0.0"]) for r in eligible_rows])
        summaries.append({
            "horizon_years": years,
            "eligible": len(values),
            "sigma_hours_min": float(np.min(values)),
            "sigma_hours_median": float(np.median(values)),
            "sigma_hours_p90": float(np.percentile(values, 90)),
            "sigma_hours_p95": float(np.percentile(values, 95)),
            "sigma_hours_max": float(np.max(values)),
            "boundary_sensitive": sum(int(r[f"h{years}y_boundary_sensitive"]) for r in eligible_rows),
        })
    write_csv(root / "results/tables/ephemeris_horizon_summary.csv", summaries)

    audit_rows = [
        {"metric": "source_rows", "value": len(source_rows)},
        {"metric": "eligible_rows", "value": eligible_count},
        {"metric": "excluded_rows", "value": len(source_rows) - eligible_count},
        {"metric": "boundary_flags_all_horizons", "value": boundary_flags},
    ]
    write_csv(root / "results/tables/ephemeris_parameter_audit.csv", audit_rows)

    generated = datetime.now().astimezone().isoformat()
    report = [
        "# Ephemeris uncertainty model report", "",
        f"- Generated: `{generated}`",
        f"- Raw file: `{raw.relative_to(root).as_posix()}`",
        f"- SHA-256 verified: `{actual_hash}`",
        f"- Source rows: **{len(source_rows)}**",
        f"- Eligible rows: **{eligible_count}**",
        f"- Excluded rows: **{len(source_rows) - eligible_count}**", "",
        "## Model", "",
        "`T_N = T_0 + N P`", "",
        "`var(T_N) = var(T_0) + N^2 var(P) + 2 N rho sigma_T0 sigma_P`", "",
        "`rho=0` is a reference scenario because covariance is unavailable, not a measured physical value.", "",
        "## Time-scale limitation", "",
        "Horizon instants are converted from UTC to JD_TDB with Astropy. They are not target-specific BJD_TDB values because no observer/target light-travel correction is applied. Candidates within 0.01 day of a cycle boundary are flagged for later source-specific verification.", "",
        "## Horizon summaries", "",
    ]
    for s in summaries:
        report.append(f"- {s['horizon_years']} y: median sigma={s['sigma_hours_median']:.6g} h; p95={s['sigma_hours_p95']:.6g} h; max={s['sigma_hours_max']:.6g} h; boundary flags={s['boundary_sensitive']}.")
    report += ["", "## Interpretation constraint", "", "Ephemeris degradation is not yet scientific utility, observability, cost, or a final ranking."]
    (root / "results/reports/ephemeris_model_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    run_manifest = {
        "generated_at": generated,
        "source_file": raw.relative_to(root).as_posix(),
        "source_sha256": actual_hash,
        "reference_utc": reference_utc.isoformat(),
        "horizons": horizons,
        "rho_values": RHO_VALUES,
        "boundary_tolerance_days": BOUNDARY_TOLERANCE_DAYS,
        "source_rows": len(source_rows),
        "eligible_rows": eligible_count,
        "excluded_rows": len(source_rows) - eligible_count,
        "python": platform.python_version(),
        "astropy": astropy.__version__,
        "numpy": np.__version__,
    }
    (root / "results/reports/ephemeris_run_manifest.json").write_text(json.dumps(run_manifest, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "source_rows": len(source_rows),
        "eligible_rows": eligible_count,
        "excluded_rows": len(source_rows) - eligible_count,
        "boundary_flags_all_horizons": boundary_flags,
        "processed_file": processed_path.relative_to(root).as_posix(),
        "report": "results/reports/ephemeris_model_report.md",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
