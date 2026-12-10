"""Audit metallicity coverage in the latest stratified TIC pilot."""

import csv
import glob
import math
from collections import Counter
from pathlib import Path

files = [
    Path(path)
    for path in glob.glob(
        "data/metadata/tic_stratified_pilot_*.csv"
    )
    if "failures" not in path
]

if not files:
    raise FileNotFoundError(
        "No stratified TIC pilot was found."
    )

path = sorted(
    files,
    key=lambda item: item.stat().st_mtime,
)[-1]


def number(value):
    """Convert a catalog value to a finite float or return None."""

    if value is None:
        return None

    text = str(value).strip()

    if text in {"", "None", "nan", "--"}:
        return None

    try:
        result = float(text)
    except ValueError:
        return None

    return result if math.isfinite(result) else None


with path.open(
    encoding="utf-8-sig",
    newline="",
) as stream:
    rows = list(csv.DictReader(stream))

values = [
    number(row.get("tic_MH"))
    for row in rows
]

available = [
    value
    for value in values
    if value is not None
]

categories = []

for value in values:
    if value is None:
        categories.append("missing_metallicity")
    elif value > -0.4:
        categories.append("metal_rich")
    elif value > -1.2:
        categories.append("intermediate_metallicity")
    elif value > -3.0:
        categories.append("metal_poor")
    else:
        categories.append("outside_published_range")

error_values = [
    number(row.get("tic_e_MH"))
    for row in rows
]

error_available = [
    value
    for value in error_values
    if value is not None
]

print("pilot_file:", path)
print("rows:", len(rows))
print("tic_MH present:", len(available))
print("tic_MH missing:", len(rows) - len(available))
print(
    "tic_MH min:",
    min(available) if available else None,
)
print(
    "tic_MH max:",
    max(available) if available else None,
)
print(
    "metallicity_categories:",
    dict(Counter(categories)),
)
print(
    "coverage_percent:",
    round(
        100 * len(available) / len(rows),
        2,
    ),
)
print("tic_e_MH present:", len(error_available))
print(
    "tic_e_MH missing:",
    len(rows) - len(error_available),
)