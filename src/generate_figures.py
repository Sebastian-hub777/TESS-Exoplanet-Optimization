"""Generate final figures and presentation tables.

Outputs:
- results/figures/01_depth_vs_tmag.png
- results/figures/02_weight_rank_comparison.png
- results/figures/03_cumulative_utility.png
- results/top_candidates_1000h.csv
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PHOTOMETRIC_FILE = Path(
    "data/processed/toi_photometric_scored.csv"
)

SENSITIVITY_FILE = Path(
    "data/processed/photometric_weight_sensitivity.csv"
)

PRIORITIZED_FILE = Path(
    "results/prioritized_candidates.csv"
)

FIGURE_DIRECTORY = Path("results/figures")

TOP_CANDIDATES_FILE = Path(
    "results/top_candidates_1000h.csv"
)

PRESENTATION_BUDGET = 1000.0
TOP_CANDIDATE_COUNT = 25


def require_file(path: Path) -> None:
    """Raise a clear error when an input file is missing."""
    if not path.exists():
        raise FileNotFoundError(
            f"Required input file was not found: {path}"
        )


def save_figure(path: Path) -> None:
    """Apply final layout, save, and close the active figure."""
    plt.tight_layout()
    plt.savefig(
        path,
        dpi=300,
        bbox_inches="tight",
    )
    plt.close()

    print(f"Created: {path}")


def create_depth_vs_tmag(
    photometric: pd.DataFrame,
) -> None:
    """Plot transit depth against TESS magnitude."""
    required = {
        "st_tmag",
        "transit_depth_ppm",
        "depth_extreme_flag",
    }
    missing = required.difference(photometric.columns)

    if missing:
        raise ValueError(
            "Photometric table is missing columns: "
            f"{sorted(missing)}"
        )

    regular = photometric.loc[
        ~photometric["depth_extreme_flag"].eq(True)
    ]

    extreme = photometric.loc[
        photometric["depth_extreme_flag"].eq(True)
    ]

    plt.figure(figsize=(10, 6))

    plt.scatter(
        regular["st_tmag"],
        regular["transit_depth_ppm"],
        s=12,
        alpha=0.35,
        color="#2878B5",
        edgecolors="none",
        label="Regular candidates",
    )

    if not extreme.empty:
        plt.scatter(
            extreme["st_tmag"],
            extreme["transit_depth_ppm"],
            s=75,
            color="#D9534F",
            edgecolors="black",
            linewidths=0.6,
            label="Depth > 500,000 ppm",
            zorder=3,
        )

    plt.yscale("log")
    plt.xlabel("TESS magnitude (Tmag)")
    plt.ylabel("Transit depth (ppm, logarithmic scale)")
    plt.title(
        "Transit depth and TESS magnitude of TOI candidates"
    )
    plt.grid(
        True,
        which="both",
        alpha=0.20,
    )
    plt.legend()

    save_figure(
        FIGURE_DIRECTORY / "01_depth_vs_tmag.png"
    )


def create_rank_comparison(
    sensitivity: pd.DataFrame,
) -> None:
    """Compare brightness- and depth-dominant ranks."""
    brightness_rank = (
        "rank_brightness_75_depth_25"
    )
    balanced_rank = "rank_balanced_50_50"
    depth_rank = "rank_depth_75_brightness_25"

    required = {
        brightness_rank,
        balanced_rank,
        depth_rank,
    }
    missing = required.difference(sensitivity.columns)

    if missing:
        raise ValueError(
            "Sensitivity table is missing columns: "
            f"{sorted(missing)}"
        )

    plt.figure(figsize=(10, 6))

    scatter = plt.scatter(
        sensitivity[brightness_rank],
        sensitivity[depth_rank],
        c=sensitivity[balanced_rank],
        cmap="viridis_r",
        s=13,
        alpha=0.55,
        edgecolors="none",
    )

    maximum_rank = max(
        sensitivity[brightness_rank].max(),
        sensitivity[depth_rank].max(),
    )

    plt.plot(
        [1, maximum_rank],
        [1, maximum_rank],
        linestyle="--",
        linewidth=1.2,
        color="#D9534F",
        label="Identical ranking",
    )

    colorbar = plt.colorbar(scatter)
    colorbar.set_label("Rank in balanced 50/50 scenario")

    plt.xlabel("Rank: brightness 75% / depth 25%")
    plt.ylabel("Rank: depth 75% / brightness 25%")
    plt.title(
        "Sensitivity of candidate ranks to photometric weights"
    )
    plt.grid(alpha=0.20)
    plt.legend()

    save_figure(
        FIGURE_DIRECTORY
        / "02_weight_rank_comparison.png"
    )


def create_cumulative_utility(
    prioritized: pd.DataFrame,
) -> None:
    """Plot cumulative utility against consumed resources."""
    required = {
        "budget_hours",
        "cumulative_resource_hours",
        "cumulative_normalized_utility",
    }
    missing = required.difference(prioritized.columns)

    if missing:
        raise ValueError(
            "Prioritized table is missing columns: "
            f"{sorted(missing)}"
        )

    plt.figure(figsize=(10, 6))

    colors = {
        500.0: "#2A9D8F",
        1000.0: "#2878B5",
        2000.0: "#E76F51",
    }

    for budget, scenario in prioritized.groupby(
        "budget_hours",
        sort=True,
    ):
        scenario = scenario.sort_values(
            "selection_order"
        )

        plt.plot(
            scenario["cumulative_resource_hours"],
            scenario["cumulative_normalized_utility"],
            linewidth=2,
            color=colors.get(float(budget)),
            label=(
                f"{budget:,.0f} h "
                f"({len(scenario)} candidates)"
            ),
        )

    plt.xlabel("Cumulative resource hours")
    plt.ylabel("Cumulative normalized utility")
    plt.title(
        "Cumulative utility under observational budgets"
    )
    plt.grid(alpha=0.25)
    plt.legend(title="Budget scenario")

    save_figure(
        FIGURE_DIRECTORY
        / "03_cumulative_utility.png"
    )


def create_top_candidates_table(
    prioritized: pd.DataFrame,
) -> None:
    """Export a concise table for the central budget scenario."""
    scenario = prioritized.loc[
        np.isclose(
            prioritized["budget_hours"],
            PRESENTATION_BUDGET,
        )
    ].copy()

    if scenario.empty:
        raise ValueError(
            "No candidates were found for the "
            f"{PRESENTATION_BUDGET:.0f}-hour scenario."
        )

    columns = [
        "selection_order",
        "toi",
        "toidisplay",
        "st_tmag",
        "transit_depth_ppm",
        "photometric_utility_score",
        "normalized_utility",
        "h1y_resource_hours_eff50",
        "utility_per_resource_hour",
        "cumulative_resource_hours",
    ]

    available_columns = [
        column
        for column in columns
        if column in scenario.columns
    ]

    top_candidates = (
        scenario.sort_values("selection_order")
        .head(TOP_CANDIDATE_COUNT)
        [available_columns]
        .copy()
    )

    top_candidates.to_csv(
        TOP_CANDIDATES_FILE,
        index=False,
    )

    print(f"Created: {TOP_CANDIDATES_FILE}")
    print(
        f"Rows in presentation table: "
        f"{len(top_candidates)}"
    )


def main() -> None:
    """Generate all final figures and the presentation table."""
    for path in (
        PHOTOMETRIC_FILE,
        SENSITIVITY_FILE,
        PRIORITIZED_FILE,
    ):
        require_file(path)

    FIGURE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    photometric = pd.read_csv(PHOTOMETRIC_FILE)
    sensitivity = pd.read_csv(SENSITIVITY_FILE)
    prioritized = pd.read_csv(PRIORITIZED_FILE)

    create_depth_vs_tmag(photometric)
    create_rank_comparison(sensitivity)
    create_cumulative_utility(prioritized)
    create_top_candidates_table(prioritized)

    print("\nPresentation outputs completed successfully.")


if __name__ == "__main__":
    main()