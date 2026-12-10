"""Sensitivity analysis for photometric utility weights."""

from pathlib import Path

import pandas as pd

from photometric_utility import calculate_photometric_utility


INPUT_FILE = Path("data/processed/toi_photometric_clean.csv")
OUTPUT_FILE = Path(
    "data/processed/photometric_weight_sensitivity.csv"
)

SCENARIOS = {
    "brightness_75_depth_25": (0.25, 0.75),
    "balanced_50_50": (0.50, 0.50),
    "depth_75_brightness_25": (0.75, 0.25),
}


def main() -> None:
    data = pd.read_csv(INPUT_FILE)

    output = data[
        [
            "toi",
            "toidisplay",
            "st_tmag",
            "transit_depth_ppm",
        ]
    ].copy()

    for name, weights in SCENARIOS.items():
        depth_weight, brightness_weight = weights

        scored = calculate_photometric_utility(
            data,
            depth_weight=depth_weight,
            brightness_weight=brightness_weight,
        ).set_index("toi")

        output[f"score_{name}"] = output["toi"].map(
            scored["photometric_utility_score"]
        )

        output[f"rank_{name}"] = output["toi"].map(
            scored["photometric_utility_rank"]
        )

    rank_columns = [
        f"rank_{name}"
        for name in SCENARIOS
    ]

    output["rank_min"] = output[rank_columns].min(axis=1)
    output["rank_max"] = output[rank_columns].max(axis=1)
    output["rank_range"] = (
        output["rank_max"] - output["rank_min"]
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    output.to_csv(OUTPUT_FILE, index=False)

    print(f"Created: {OUTPUT_FILE}")
    print(f"Rows: {len(output)}")

    print("\nRank correlations:")
    print(
        output[rank_columns]
        .corr(method="spearman")
        .round(4)
        .to_string()
    )

    print("\nLargest rank changes:")
    print(
        output.sort_values(
            "rank_range",
            ascending=False,
        )[
            [
                "toi",
                "st_tmag",
                "transit_depth_ppm",
                *rank_columns,
                "rank_range",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()