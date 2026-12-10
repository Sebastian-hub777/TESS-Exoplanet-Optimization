"""Relative photometric utility score for TOI prioritization.

This score is not an instrumental SNR.
"""

from pathlib import Path

import numpy as np
import pandas as pd


INPUT_FILE = Path("data/processed/toi_photometric_clean.csv")
OUTPUT_FILE = Path("data/processed/toi_photometric_scored.csv")


def robust_scale(series: pd.Series) -> pd.Series:
    """Scale a numeric series using its median and IQR."""
    median = series.median()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    if not np.isfinite(iqr) or iqr <= 0:
        raise ValueError("Cannot robust-scale a series with a non-positive IQR.")

    return (series - median) / iqr


def calculate_photometric_utility(
    data: pd.DataFrame,
    depth_weight: float = 0.5,
    brightness_weight: float = 0.5,
) -> pd.DataFrame:
    """Calculate relative utility from transit depth and TESS magnitude."""
    required = {"toi", "st_tmag", "transit_depth_ppm"}
    missing = required.difference(data.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if depth_weight < 0 or brightness_weight < 0:
        raise ValueError("Weights must be non-negative.")

    weight_sum = depth_weight + brightness_weight
    if weight_sum <= 0:
        raise ValueError("At least one weight must be positive.")

    result = data.copy()

    if result[["st_tmag", "transit_depth_ppm"]].isna().any().any():
        raise ValueError("Photometric inputs contain missing values.")

    if result["transit_depth_ppm"].le(0).any():
        raise ValueError("Transit depths must be positive.")

    depth_weight = depth_weight / weight_sum
    brightness_weight = brightness_weight / weight_sum

    result["log_depth"] = np.log10(
        1.0 + result["transit_depth_ppm"]
    )
    result["depth_component"] = robust_scale(result["log_depth"])
    result["brightness_component"] = robust_scale(-result["st_tmag"])

    result["photometric_utility_score"] = (
        depth_weight * result["depth_component"]
        + brightness_weight * result["brightness_component"]
    )

    result["photometric_utility_rank"] = (
        result["photometric_utility_score"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    return result.sort_values(
        ["photometric_utility_rank", "toi"],
        ascending=[True, True],
    )


def main() -> None:
    data = pd.read_csv(INPUT_FILE)
    scored = calculate_photometric_utility(data)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(OUTPUT_FILE, index=False)

    print(f"Created: {OUTPUT_FILE}")
    print(f"Rows: {len(scored)}")
    print(
        scored[
            [
                "photometric_utility_rank",
                "toi",
                "st_tmag",
                "transit_depth_ppm",
                "depth_extreme_flag",
                "photometric_utility_score",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()