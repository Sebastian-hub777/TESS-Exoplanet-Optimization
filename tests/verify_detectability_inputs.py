"""Validate uncertainty conventions for photometric detectability inputs."""

import csv
import glob
import math

paths = sorted(
    glob.glob("data/raw/nasa_exoplanet_archive/toi_*.csv")
)

if not paths:
    raise FileNotFoundError(
        "No TOI snapshot was found under "
        "data/raw/nasa_exoplanet_archive/"
    )

path = paths[-1]

with open(
    path,
    encoding="utf-8-sig",
    newline="",
) as stream:
    rows = list(csv.DictReader(stream))

pairs = [
    ("pl_trandeperr1", "pl_trandeperr2"),
    ("st_tmagerr1", "st_tmagerr2"),
]

print("file:", path)
print("rows:", len(rows))

for upper, lower in pairs:
    values = [
        (
            abs(float(row[upper])),
            abs(float(row[lower])),
        )
        for row in rows
        if row.get(upper, "").strip()
        and row.get(lower, "").strip()
    ]

    differences = [
        abs(upper_value - lower_value)
        for upper_value, lower_value in values
    ]

    mismatches = [
        difference
        for (upper_value, lower_value), difference
        in zip(values, differences)
        if not math.isclose(
            upper_value,
            lower_value,
            rel_tol=1e-9,
            abs_tol=1e-12,
        )
    ]

    print(
        upper,
        lower,
        "pairs=", len(values),
        "mismatches=", len(mismatches),
        "max_abs_difference=",
        max(differences) if differences else 0,
    )