"""Low-volume TIC pilot query using the official MAST HTTP API.

This workaround intentionally avoids importing astroquery/astropy because a
Windows App Control policy blocked an Astropy compiled extension. It queries
one TIC only, downloads no light curves, and preserves provenance.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

MAST_URL = "https://mast.stsci.edu/api/v0/invoke"
CANDIDATE_NAMES = {
    "ID", "Tmag", "e_Tmag", "GAIAmag", "e_GAIAmag", "Bmag", "e_Bmag",
    "Vmag", "e_Vmag", "umag", "e_umag", "gmag", "e_gmag", "rmag",
    "e_rmag", "imag", "e_imag", "zmag", "e_zmag", "Jmag", "e_Jmag",
    "Hmag", "e_Hmag", "Kmag", "e_Kmag", "Teff", "e_Teff", "ebv",
    "e_ebv", "contratio", "numcont", "ra", "dec", "version"
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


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
    request_object = {
        "service": "Mast.Catalogs.Filtered.Tic.Rows",
        "params": {
            "columns": "*",
            "filters": [{"paramName": "ID", "values": [str(tic_id)]}],
        },
        "format": "json",
        "pagesize": 10,
        "page": 1,
        "removenullcolumns": False,
        "timeout": 60,
    }

    print(f"Querying official MAST API for TOI {toi}, TIC {tic_id}...")
    response = requests.post(
        MAST_URL,
        data={"request": json.dumps(request_object)},
        headers={
            "Accept": "application/json",
            "User-Agent": "TESS-Prioritization-Q1/0.1 academic-pilot",
        },
        timeout=90,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("status") == "ERROR":
        raise RuntimeError(payload.get("msg", payload))

    data = payload.get("data", [])
    fields = payload.get("fields", [])
    if len(data) != 1:
        raise RuntimeError(f"Expected 1 TIC row for {tic_id}; received {len(data)}")

    row = data[0]
    field_names = [field["name"] for field in fields] if fields else list(row)
    selected = [name for name in field_names if name in CANDIDATE_NAMES]

    metadata_dir = root / "data/metadata"
    reports_dir = root / "results/reports"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    csv_path = metadata_dir / f"tic_pilot_{tic_id}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=field_names, extrasaction="ignore")
        writer.writeheader()
        writer.writerow(row)

    retrieved = datetime.now(timezone.utc).isoformat()
    report_path = reports_dir / f"tic_pilot_{tic_id}_schema.txt"
    lines = [
        "MAST TIC HTTP pilot query",
        f"retrieved_at_utc: {retrieved}",
        f"toi: {toi}",
        f"tic_id: {tic_id}",
        f"returned_rows: {len(data)}",
        f"returned_columns: {len(field_names)}",
        "",
        "candidate_photometry_and_stellar_columns:",
    ]
    for name in selected:
        lines.append(f"{name}: {row.get(name)}")
    lines += ["", "all_columns:", *field_names]
    report_path.write_text("\n".join(map(str, lines)) + "\n", encoding="utf-8")

    manifest = {
        "retrieved_at_utc": retrieved,
        "catalog": "MAST TESS Input Catalog",
        "endpoint": MAST_URL,
        "request": request_object,
        "toi": toi,
        "tic_id": tic_id,
        "returned_rows": len(data),
        "returned_columns": len(field_names),
        "candidate_columns": selected,
        "pilot_csv": csv_path.relative_to(root).as_posix(),
        "pilot_csv_sha256": sha256(csv_path),
        "schema_report": report_path.relative_to(root).as_posix(),
        "purpose": "low-volume calibration-input audit; not light-curve acquisition",
        "implementation_note": "Direct official MAST HTTP API; astroquery bypassed because Windows App Control blocked an Astropy DLL.",
    }
    manifest_path = metadata_dir / f"tic_pilot_{tic_id}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "toi": toi,
        "tic_id": tic_id,
        "returned_rows": len(data),
        "returned_columns": len(field_names),
        "candidate_columns": selected,
        "report": report_path.relative_to(root).as_posix(),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
