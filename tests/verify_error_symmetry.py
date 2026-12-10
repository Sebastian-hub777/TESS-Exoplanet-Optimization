import csv
import glob
import math

path = sorted(glob.glob("data/raw/nasa_exoplanet_archive/toi_*.csv"))[-1]
with open(path, encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))

pairs = [
    ("pl_orbpererr1", "pl_orbpererr2"),
    ("pl_tranmiderr1", "pl_tranmiderr2"),
    ("pl_trandurherr1", "pl_trandurherr2"),
]

print("file:", path)
print("rows:", len(rows))

for upper, lower in pairs:
    values = [
        (abs(float(row[upper])), abs(float(row[lower])))
        for row in rows
        if row.get(upper, "").strip() and row.get(lower, "").strip()
    ]
    differences = [abs(a - b) for a, b in values]
    mismatches = [
        difference
        for (a, b), difference in zip(values, differences)
        if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    ]
    print(
        upper,
        lower,
        "pairs=", len(values),
        "mismatches=", len(mismatches),
        "max_abs_difference=", max(differences) if differences else 0,
    )
