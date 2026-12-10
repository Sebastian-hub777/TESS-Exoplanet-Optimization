"""Audit stellar-parameter coverage for photometric transformations."""

import csv
import glob
import math
from collections import Counter
from pathlib import Path

pilot_files = [
    Path(path)
    for path in glob.glob(
        "data/metadata/tic_stratified_pilot_*.csv"
    )
    if "failures" not in path
]

if not pilot_files:
    raise FileNotFoundError(
        "No stratified TIC pilot CSV was found."
    )

pilot_path = sorted(
    pilot_files,
    key=lambda path: path.stat().st_mtime,
)[-1]

applicability_path = Path(
    "results/tables/"
    "photometric_transformation_applicability.csv"
)

if not applicability_path.exists():
    raise FileNotFoundError(applicability_path)


def number(value):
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


with pilot_path.open(
    encoding="utf-8-sig",
    newline="",
) as stream:
    pilot_rows = list(csv.DictReader(stream))

with applicability_path.open(
    encoding="utf-8-sig",
    newline="",
) as stream:
    applicability_rows = list(csv.DictReader(stream))

applicability = {
    str(row["tic_id"]): row
    for row in applicability_rows
}

parameters = [
    "tic_logg",
    "tic_e_logg",
    "tic_rad",
    "tic_e_rad",
    "tic_mass",
    "tic_e_mass",
    "tic_lum",
    "tic_e_lum",
]

print("pilot_file:", pilot_path)
print("rows:", len(pilot_rows))
print()

for parameter in parameters:
    values = [
        number(row.get(parameter))
        for row in pilot_rows
    ]

    available = [
        value
        for value in values
        if value is not None
    ]

    print(
        parameter,
        "present=", len(available),
        "missing=", len(values) - len(available),
        "min=", min(available) if available else None,
        "max=", max(available) if available else None,
    )

output_rows = []

for row in pilot_rows:
    tic_id = str(row["tic_id"])
    logg = number(row.get("tic_logg"))
    color_ok = (
        applicability.get(
            tic_id,
            {},
        ).get(
            "eligible_color_domain",
            "0",
        )
        == "1"
    )

    # These are descriptive study bins, not Bilir et al. criteria.
    if logg is None:
        gravity_class = "missing_logg"
    elif logg >= 4.0:
        gravity_class = "high_gravity_candidate"
    elif logg >= 3.5:
        gravity_class = "intermediate_gravity"
    else:
        gravity_class = "low_gravity_candidate"

    output_rows.append(
        {
            "toi": row.get("toi"),
            "tic_id": tic_id,
            "tic_logg": (
                logg
                if logg is not None
                else ""
            ),
            "gravity_class": gravity_class,
            "eligible_color_domain": int(color_ok),
            "candidate_for_dwarf_transformation": int(
                color_ok
                and logg is not None
                and logg >= 4.0
            ),
        }
    )

output_path = Path(
    "results/tables/"
    "photometric_transformation_stellar_class.csv"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

with output_path.open(
    "w",
    encoding="utf-8",
    newline="",
) as stream:
    writer = csv.DictWriter(
        stream,
        fieldnames=list(output_rows[0]),
    )
    writer.writeheader()
    writer.writerows(output_rows)

gravity_counts = Counter(
    row["gravity_class"]
    for row in output_rows
)

combined = sum(
    int(
        row[
            "candidate_for_dwarf_transformation"
        ]
    )
    for row in output_rows
)

print()
print("gravity_classes:", dict(gravity_counts))
print(
    "color_and_high_gravity_candidates:",
    combined,
)
print(
    "combined_coverage_percent:",
    round(
        100 * combined / len(output_rows),
        2,
    ),
)
print("output:", output_path)