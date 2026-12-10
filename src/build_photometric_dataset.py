"""Build the photometric dataset used by the utility score.

Reads the newest raw TOI snapshot, verifies its SHA-256 against the
acquisition manifest and writes data/processed/toi_photometric_clean.csv.
No row is removed: invalid or extreme records are only flagged.

Output columns:
- identifiers: toi, toidisplay, toipfx, ctoi_alias
- TESS magnitude: st_tmag, st_tmagerr1, st_tmagerr2
- transit depth: transit_depth_ppm (from pl_trandep) and its errors/flags
- derived: transit_depth_fraction, transit_depth_percent
- quality: valid_photometry, depth_extreme_flag (> 500,000 ppm)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data/raw/nasa_exoplanet_archive"
META_DIR = ROOT / "data/metadata"
OUTPUT_FILE = ROOT / "data/processed/toi_photometric_clean.csv"

EXTREME_DEPTH_PPM = 500_000.0

SOURCE_COLUMNS = [
    "toi", "toidisplay", "toipfx", "ctoi_alias",
    "st_tmag", "st_tmagerr1", "st_tmagerr2",
    "pl_trandep", "pl_trandeperr1", "pl_trandeperr2",
    "pl_trandepsymerr", "pl_trandeplim",
]


def newest(folder: Path, pattern: str) -> Path:
    files = sorted(folder.glob(pattern), key=lambda p: p.stat().st_mtime)
    if not files:
        raise FileNotFoundError(f"No se encontro {pattern} en {folder}")
    return files[-1]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_photometric_table(raw: pd.DataFrame) -> pd.DataFrame:
    """Select photometric inputs and add derived columns and flags."""
    missing = set(SOURCE_COLUMNS).difference(raw.columns)
    if missing:
        raise ValueError(f"Missing raw columns: {sorted(missing)}")

    data = raw[SOURCE_COLUMNS].rename(
        columns={"pl_trandep": "transit_depth_ppm"}
    ).copy()

    depth = pd.to_numeric(data["transit_depth_ppm"], errors="coerce")
    tmag = pd.to_numeric(data["st_tmag"], errors="coerce")

    data["transit_depth_fraction"] = depth / 1e6
    data["transit_depth_percent"] = depth / 1e4
    data["valid_photometry"] = (
        np.isfinite(depth) & np.isfinite(tmag) & depth.gt(0)
    )
    data["depth_extreme_flag"] = depth.gt(EXTREME_DEPTH_PPM)

    if data["toi"].duplicated().any():
        raise ValueError("Duplicate TOI identifiers in raw snapshot.")

    return data


def main() -> None:
    raw_file = newest(RAW_DIR, "toi_*.csv")
    manifest = json.loads(
        newest(META_DIR, "toi_manifest_*.json").read_text(encoding="utf-8")
    )
    actual = sha256(raw_file)
    if actual != manifest.get("sha256"):
        raise RuntimeError(
            f"SHA-256 no coincide: esperado={manifest.get('sha256')}, actual={actual}"
        )

    raw = pd.read_csv(raw_file, encoding="utf-8-sig")
    table = build_photometric_table(raw)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUTPUT_FILE, index=False)

    print(f"Created: {OUTPUT_FILE.relative_to(ROOT)}")
    print(f"Rows: {len(table)}")
    print(f"Valid photometry: {int(table['valid_photometry'].sum())}")
    print(f"Extreme depths (> {EXTREME_DEPTH_PPM:,.0f} ppm): "
          f"{int(table['depth_extreme_flag'].sum())}")


if __name__ == "__main__":
    main()
