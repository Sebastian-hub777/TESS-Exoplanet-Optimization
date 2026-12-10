"""Final audit of the TOI prioritization program."""

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INTEGRATED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated_candidates.csv"
)

PRIORITIZED_FILE = (
    PROJECT_ROOT
    / "results"
    / "prioritized_candidates.csv"
)

SUMMARY_FILE = (
    PROJECT_ROOT
    / "results"
    / "budget_summary.csv"
)

TOP_FILE = (
    PROJECT_ROOT
    / "results"
    / "top_candidates_1000h.csv"
)

PIPELINE_LOG = (
    PROJECT_ROOT
    / "results"
    / "pipeline_execution_log.txt"
)

AUDIT_FILE = (
    PROJECT_ROOT
    / "results"
    / "final_audit.txt"
)


def check(condition: bool, message: str) -> str:
    """Raise an error when an audit requirement fails."""
    if not condition:
        raise AssertionError(message)

    return f"PASS | {message}"


def main() -> None:
    """Validate final datasets, budgets, figures, and evidence."""
    required_files = [
        INTEGRATED_FILE,
        PRIORITIZED_FILE,
        SUMMARY_FILE,
        TOP_FILE,
        PIPELINE_LOG,
        PROJECT_ROOT
        / "results"
        / "figures"
        / "01_depth_vs_tmag.png",
        PROJECT_ROOT
        / "results"
        / "figures"
        / "02_weight_rank_comparison.png",
        PROJECT_ROOT
        / "results"
        / "figures"
        / "03_cumulative_utility.png",
    ]

    lines = [
        "TESS PRIORITIZATION FINAL TECHNICAL AUDIT",
        "=" * 48,
    ]

    for path in required_files:
        relative = path.relative_to(PROJECT_ROOT)
        lines.append(
            check(
                path.exists() and path.stat().st_size > 0,
                f"File exists and is non-empty: {relative}",
            )
        )

    integrated = pd.read_csv(INTEGRATED_FILE)
    prioritized = pd.read_csv(PRIORITIZED_FILE)
    summary = pd.read_csv(SUMMARY_FILE)
    top = pd.read_csv(TOP_FILE)

    lines.append(
        check(
            len(integrated) == 8175,
            "Integrated dataset contains 8,175 candidates",
        )
    )
    lines.append(
        check(
            integrated["toi"].nunique() == 8175,
            "Integrated TOI identifiers are unique",
        )
    )
    lines.append(
        check(
            int(integrated["cost_match_found"].sum()) == 8175,
            "All 8,175 TOI identifiers matched the cost table",
        )
    )
    lines.append(
        check(
            int(integrated["valid_h1y_cost"].sum()) == 8034,
            "Exactly 8,034 candidates have valid H1 costs",
        )
    )

    expected_budgets = {500.0, 1000.0, 2000.0}
    actual_budgets = set(
        summary["budget_hours"].astype(float)
    )

    lines.append(
        check(
            actual_budgets == expected_budgets,
            "Budget summary contains 500, 1,000, and 2,000 hours",
        )
    )

    for budget, scenario in prioritized.groupby(
        "budget_hours"
    ):
        costs = scenario["h1y_resource_hours_eff50"]
        used = float(costs.sum())

        lines.append(
            check(
                np.isfinite(costs).all() and costs.gt(0).all(),
                f"Budget {budget:.0f}: costs are positive and finite",
            )
        )
        lines.append(
            check(
                used <= float(budget) + 1e-9,
                (
                    f"Budget {budget:.0f}: used {used:.4f} "
                    "hours without exceeding the limit"
                ),
            )
        )
        lines.append(
            check(
                not scenario["toi"].duplicated().any(),
                f"Budget {budget:.0f}: selected TOI are unique",
            )
        )

    lines.append(
        check(
            len(top) == 25,
            "Presentation table contains 25 candidates",
        )
    )
    lines.append(
        check(
            top["toi"].nunique() == 25,
            "Presentation-table TOI identifiers are unique",
        )
    )

    pipeline_text = PIPELINE_LOG.read_text(
        encoding="utf-8",
        errors="replace",
    )

    lines.append(
        check(
            "PIPELINE COMPLETED SUCCESSFULLY" in pipeline_text,
            "Pipeline execution log records successful completion",
        )
    )
    lines.append(
        check(
            (
                "All expected outputs exist "
                "and all tests passed."
            ) in pipeline_text,
            "Pipeline log confirms outputs and tests",
        )
    )

    lines.extend(
        [
            "",
            "FINAL STATUS: ALL TECHNICAL AUDIT CHECKS PASSED",
            f"Integrated candidates: {len(integrated)}",
            (
                "Valid H1-cost candidates: "
                f"{int(integrated['valid_h1y_cost'].sum())}"
            ),
            f"Budget scenarios: {len(summary)}",
            f"Presentation candidates: {len(top)}",
        ]
    )

    AUDIT_FILE.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    print("\n".join(lines))
    print(f"\nCreated: {AUDIT_FILE.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()