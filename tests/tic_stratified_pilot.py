"""Deterministic stratified pilot of the MAST TESS Input Catalog.

Selects 45 unique TIC hosts across Tmag, Teff, transit-depth, hemisphere, and
shared-TIC strata. Queries the official MAST HTTP API one TIC at a time with
retry/backoff. Downloads no light curves and does not alter raw TOI data.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests

MAST_URL = "https://mast.stsci.edu/api/v0/invoke"
TARGET_SAMPLE_SIZE = 45
REQUEST_DELAY_SECONDS = 0.25
MAX_ATTEMPTS = 4
BANDS = [
    "Tmag", "e_Tmag", "GAIAmag", "e_GAIAmag", "Bmag", "e_Bmag",
    "Vmag", "e_Vmag", "umag", "e_umag", "gmag", "e_gmag", "rmag",
    "e_rmag", "imag", "e_imag", "zmag", "e_zmag", "Jmag", "e_Jmag",
    "Hmag", "e_Hmag", "Kmag", "e_Kmag", "Teff", "e_Teff","logg",
"e_logg","rad","e_rad","mass","e_mass","lum","e_lum","MH",
"e_MH", "ebv","e_ebv", "contratio", "numcont", "ra", "dec", "version"
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def tmag_bin(x):
    return "bright_lt8" if x < 8 else "intermediate_8to12" if x < 12 else "faint_ge12"


def teff_bin(x):
    return "cool_lt4500" if x < 4500 else "solar_4500to6500" if x < 6500 else "hot_ge6500"


def depth_bin(x):
    return "shallow_lt1000" if x < 1000 else "medium_1000to10000" if x <= 10000 else "deep_gt10000"


def is_present(value) -> bool:
    return value is not None and str(value).strip() not in {"", "None", "nan", "--"}


def query_tic(session: requests.Session, tic_id: int) -> dict:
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
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = session.post(
                MAST_URL,
                data={"request": json.dumps(request_object)},
                timeout=90,
            )
            response.raise_for_status()
            payload = response.json()
            if payload.get("status") == "ERROR":
                raise RuntimeError(payload.get("msg", payload))
            data = payload.get("data", [])
            if len(data) != 1:
                raise RuntimeError(f"TIC {tic_id}: expected 1 row, received {len(data)}")
            return data[0]
        except Exception as exc:
            last_error = exc
            if attempt < MAX_ATTEMPTS:
                time.sleep(2 ** (attempt - 1))
    raise RuntimeError(f"TIC {tic_id} failed after {MAX_ATTEMPTS} attempts: {last_error}")


def select_sample(rows: list[dict]) -> list[dict]:
    tic_counts = Counter(row["tid"] for row in rows)
    unique = {}
    for row in rows:
        tic = row["tid"]
        tmag, teff, depth, dec = map(num, (row.get("st_tmag"), row.get("st_teff"), row.get("pl_trandep"), row.get("dec")))
        if tic in unique or None in (tmag, teff, depth, dec):
            continue
        candidate = dict(row)
        candidate.update({
            "stratum_tmag": tmag_bin(tmag),
            "stratum_teff": teff_bin(teff),
            "stratum_depth": depth_bin(depth),
            "hemisphere": "north" if dec >= 0 else "south",
            "shared_tic": int(tic_counts[tic] > 1),
            "tic_multiplicity_records": tic_counts[tic],
        })
        unique[tic] = candidate

    groups = defaultdict(list)
    for row in unique.values():
        key = (row["stratum_tmag"], row["stratum_teff"], row["stratum_depth"])
        groups[key].append(row)
    for values in groups.values():
        values.sort(key=lambda r: (int(float(r["tid"])), float(r["toi"])))

    selected, used = [], set()
    ordered_keys = sorted(groups)
    # First pass: one object from each populated 3-D cell.
    for key in ordered_keys:
        row = groups[key][0]
        selected.append(row); used.add(row["tid"])
    # Second pass: prioritize shared TICs not yet represented.
    shared = sorted((r for r in unique.values() if r["shared_tic"] and r["tid"] not in used),
                    key=lambda r: (-r["tic_multiplicity_records"], int(float(r["tid"]))))
    for row in shared:
        if len(selected) >= TARGET_SAMPLE_SIZE: break
        selected.append(row); used.add(row["tid"])
    # Fill remaining slots by round-robin through strata, deterministic by TIC ID.
    level = 1
    while len(selected) < TARGET_SAMPLE_SIZE:
        added = False
        for key in ordered_keys:
            values = groups[key]
            if level < len(values):
                row = values[level]
                if row["tid"] not in used:
                    selected.append(row); used.add(row["tid"]); added = True
                    if len(selected) >= TARGET_SAMPLE_SIZE: break
        if not added: break
        level += 1
    if len(selected) != TARGET_SAMPLE_SIZE:
        raise RuntimeError(f"Could select only {len(selected)} unique TICs")
    return selected


def write_csv(path: Path, rows: list[dict], fields: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(rows)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    raw_files = sorted((root / "data/raw/nasa_exoplanet_archive").glob("toi_*.csv"))
    if not raw_files: raise FileNotFoundError("No TOI snapshot found")
    raw = raw_files[-1]
    with raw.open(encoding="utf-8-sig", newline="") as stream:
        source = list(csv.DictReader(stream))

    selected = select_sample(source)
    session = requests.Session()
    session.headers.update({"Accept": "application/json", "User-Agent": "TESS-Prioritization-Q1/0.1 academic-stratified-pilot"})

    output = []
    failures = []
    for index, row in enumerate(selected, start=1):
        tic_id = int(float(row["tid"]))
        print(f"[{index:02d}/{len(selected)}] TIC {tic_id} (TOI {row['toi']})")
        try:
            tic = query_tic(session, tic_id)
            result = {
                "selection_index": index, "toi": row["toi"], "tic_id": tic_id,
                "toi_tmag": row.get("st_tmag", ""), "toi_teff": row.get("st_teff", ""),
                "toi_depth_ppm": row.get("pl_trandep", ""), "toi_ra_deg": row.get("ra", ""),
                "toi_dec_deg": row.get("dec", ""), "stratum_tmag": row["stratum_tmag"],
                "stratum_teff": row["stratum_teff"], "stratum_depth": row["stratum_depth"],
                "hemisphere": row["hemisphere"], "shared_tic": row["shared_tic"],
                "tic_multiplicity_records": row["tic_multiplicity_records"],
            }
            for field in ["ID", *BANDS]: result[f"tic_{field}"] = tic.get(field)
            output.append(result)
        except Exception as exc:
            failures.append({"selection_index": index, "toi": row["toi"], "tic_id": tic_id, "error": str(exc)})
        time.sleep(REQUEST_DELAY_SECONDS)

    metadata = root / "data/metadata"; tables = root / "results/tables"; reports = root / "results/reports"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    sample_path = metadata / f"tic_stratified_pilot_{stamp}.csv"
    fields = list(output[0]) if output else ["selection_index", "toi", "tic_id"]
    write_csv(sample_path, output, fields)
    failure_path = metadata / f"tic_stratified_pilot_failures_{stamp}.csv"
    write_csv(failure_path, failures, ["selection_index", "toi", "tic_id", "error"])

    coverage_rows = []
    for field in BANDS:
        values = [r.get(f"tic_{field}") for r in output]
        present = sum(is_present(v) for v in values)
        coverage_rows.append({"field": field, "present": present, "missing": len(output)-present,
                              "coverage_percent": round(100*present/len(output), 4) if output else 0})
    coverage_path = tables / "tic_photometry_coverage.csv"
    write_csv(coverage_path, coverage_rows, ["field", "present", "missing", "coverage_percent"])

    stratum_counts = Counter((r["stratum_tmag"], r["stratum_teff"], r["stratum_depth"], r["hemisphere"]) for r in output)
    report_path = reports / "tic_stratified_pilot_report.md"
    report = ["# Stratified TIC pilot report", "", f"- Generated UTC: `{datetime.now(timezone.utc).isoformat()}`",
              f"- Requested TICs: **{len(selected)}**", f"- Successful TICs: **{len(output)}**",
              f"- Failed TICs: **{len(failures)}**", "", "## Photometric coverage", ""]
    report += [f"- `{r['field']}`: {r['present']}/{len(output)} ({r['coverage_percent']}%)" for r in coverage_rows]
    report += ["", "## Stratum counts", ""]
    report += [f"- `{k}`: {v}" for k,v in sorted(stratum_counts.items())]
    report += ["", "## Interpretation constraint", "",
               "This pilot measures field availability in a deterministic stratified sample. It does not estimate full-catalog coverage and does not define detectability or priority."]
    report_path.write_text("\n".join(report)+"\n", encoding="utf-8")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(), "source_file": raw.relative_to(root).as_posix(),
        "source_sha256": sha256(raw), "selection_method": "deterministic 3x3x3 strata plus shared-TIC priority and round-robin fill",
        "requested": len(selected), "successful": len(output), "failed": len(failures), "mast_endpoint": MAST_URL,
        "service": "Mast.Catalogs.Filtered.Tic.Rows", "sample_file": sample_path.relative_to(root).as_posix(),
        "sample_sha256": sha256(sample_path) if sample_path.exists() else None,
        "coverage_file": coverage_path.relative_to(root).as_posix(), "report": report_path.relative_to(root).as_posix(),
        "purpose": "photometric-coverage pilot; no light curves downloaded"
    }
    manifest_path = metadata / f"tic_stratified_pilot_manifest_{stamp}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps({"status":"ok" if not failures else "partial", "requested":len(selected),
                      "successful":len(output), "failed":len(failures), "sample":sample_path.relative_to(root).as_posix(),
                      "coverage":coverage_path.relative_to(root).as_posix(), "report":report_path.relative_to(root).as_posix()}, indent=2))
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
