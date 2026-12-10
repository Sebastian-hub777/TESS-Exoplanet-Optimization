"""Pilot query of one TOI host in the MAST TESS Input Catalog.

This is a low-volume schema and photometry audit. It does not download light
curves and does not modify the raw TOI snapshot.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from astroquery.mast import Catalogs

KEYWORDS = ("mag", "gaia", "bp", "rp", "jmag", "hmag", "kmag", "teff", "color")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    raw_files = sorted((root / "data/raw/nasa_exoplanet_archive").glob("toi_*.csv"))
    if not raw_files:
        raise FileNotFoundError("No TOI snapshot found")

    raw = raw_files[-1]
    with raw.open(encoding="utf-8-sig", newline="") as stream:
        first = next(csv.DictReader(stream))

    tic_id = int(float(first["tid"]))
    toi = first["toi"]
    print(f"Querying MAST TIC for TOI {toi}, TIC {tic_id}...")

    table = Catalogs.query_criteria(catalog="Tic", ID=tic_id)
    if len(table) != 1:
        raise RuntimeError(f"Expected 1 TIC row for {tic_id}; received {len(table)}")

    metadata_dir = root / "data/metadata"
    reports_dir = root / "results/reports"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    csv_path = metadata_dir / f"tic_pilot_{tic_id}.csv"
    table.write(csv_path, format="ascii.csv", overwrite=True)

    selected = [name for name in table.colnames if any(k in name.lower() for k in KEYWORDS)]
    row = table[0]
    lines = [
        "MAST TIC pilot query",
        f"retrieved_at_utc: {datetime.now(timezone.utc).isoformat()}",
        f"toi: {toi}",
        f"tic_id: {tic_id}",
        f"returned_rows: {len(table)}",
        f"returned_columns: {len(table.colnames)}",
        "",
        "candidate_photometry_and_stellar_columns:",
    ]
    for name in selected:
        lines.append(f"{name}: {row[name]}")
    lines += ["", "all_columns:", *table.colnames]

    report_path = reports_dir / f"tic_pilot_{tic_id}_schema.txt"
    report_path.write_text("\n".join(map(str, lines)) + "\n", encoding="utf-8")

    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "catalog": "MAST TESS Input Catalog",
        "query": {"catalog": "Tic", "ID": tic_id},
        "toi": toi,
        "tic_id": tic_id,
        "returned_rows": len(table),
        "returned_columns": len(table.colnames),
        "candidate_columns": selected,
        "pilot_csv": csv_path.relative_to(root).as_posix(),
        "schema_report": report_path.relative_to(root).as_posix(),
        "purpose": "low-volume calibration-input audit; not light-curve acquisition",
    }
    manifest_path = metadata_dir / f"tic_pilot_{tic_id}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "toi": toi,
        "tic_id": tic_id,
        "returned_rows": len(table),
        "returned_columns": len(table.colnames),
        "candidate_columns": selected,
        "report": report_path.relative_to(root).as_posix(),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
