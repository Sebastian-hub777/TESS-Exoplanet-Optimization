"""Audit applicability of a published multiband transformation."""

import csv
import glob
import math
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
        "No stratified TIC pilot CSV was found."
    )

path = sorted(
    files,
    key=lambda item: item.stat().st_mtime,
)[-1]

with path.open(
    encoding="utf-8-sig",
    newline="",
) as stream:
    rows = list(csv.DictReader(stream))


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


results = []

for row in rows:
    bmag = number(row.get("tic_Bmag"))
    vmag = number(row.get("tic_Vmag"))
    jmag = number(row.get("tic_Jmag"))
    hmag = number(row.get("tic_Hmag"))
    kmag = number(row.get("tic_Kmag"))
    ebv = number(row.get("tic_ebv"))

    missing = [
        name
        for name, value in {
            "Bmag": bmag,
            "Vmag": vmag,
            "Jmag": jmag,
            "Hmag": hmag,
            "Kmag": kmag,
            "ebv": ebv,
        }.items()
        if value is None
    ]

    if missing:
        results.append(
            {
                "toi": row.get("toi"),
                "tic_id": row.get("tic_id"),
                "eligible_color_domain": 0,
                "reason": "missing_" + "_".join(missing),
                "bv0": "",
                "jh0": "",
                "hk0": "",
            }
        )
        continue

    # Reference R_V = 3.1 extinction scenario.
    # A_B = 4.1 E(B-V), A_V = 3.1 E(B-V).
    # Bilir et al. use A_J = 0.887 E(B-V),
    # A_H = 0.565 E(B-V), A_Ks = 0.382 E(B-V).
    b0 = bmag - 4.1 * ebv
    v0 = vmag - 3.1 * ebv
    j0 = jmag - 0.887 * ebv
    h0 = hmag - 0.565 * ebv
    k0 = kmag - 0.382 * ebv

    bv0 = b0 - v0
    jh0 = j0 - h0
    hk0 = h0 - k0

    reasons = []

    if not 0.30 < bv0 < 1.70:
        reasons.append("bv0_outside_domain")

    if not 0.00 < jh0 < 0.98:
        reasons.append("jh0_outside_domain")

    if not -0.23 < hk0 < 0.63:
        reasons.append("hk0_outside_domain")

    results.append(
        {
            "toi": row.get("toi"),
            "tic_id": row.get("tic_id"),
            "eligible_color_domain": int(not reasons),
            "reason": ";".join(reasons),
            "bv0": bv0,
            "jh0": jh0,
            "hk0": hk0,
        }
    )

output = Path(
    "results/tables/"
    "photometric_transformation_applicability.csv"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True,
)

with output.open(
    "w",
    encoding="utf-8",
    newline="",
) as stream:
    writer = csv.DictWriter(
        stream,
        fieldnames=[
            "toi",
            "tic_id",
            "eligible_color_domain",
            "reason",
            "bv0",
            "jh0",
            "hk0",
        ],
    )
    writer.writeheader()
    writer.writerows(results)

eligible = sum(
    int(row["eligible_color_domain"])
    for row in results
)

print("pilot_file:", path)
print("rows:", len(results))
print("eligible_color_domain:", eligible)
print("outside_or_missing:", len(results) - eligible)
print(
    "coverage_percent:",
    round(100 * eligible / len(results), 2),
)
print("output:", output)