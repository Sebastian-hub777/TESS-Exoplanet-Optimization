"""Run the complete TOI prioritization pipeline.

The pipeline executes every reproducible processing stage and then
runs the complete automated test suite.
"""

from pathlib import Path
import subprocess
import sys
import time


PROJECT_ROOT = Path(__file__).resolve().parent.parent

PIPELINE_STEPS = [
    (
        "Photometric dataset",
        PROJECT_ROOT / "src" / "build_photometric_dataset.py",
    ),
    (
        "Photometric utility",
        PROJECT_ROOT / "src" / "photometric_utility.py",
    ),
    (
        "Photometric weight sensitivity",
        PROJECT_ROOT / "src" / "sensitivity_photometric.py",
    ),
    (
        "Photometric and cost integration",
        PROJECT_ROOT / "src" / "integrate_candidates.py",
    ),
    (
        "Budget optimization",
        PROJECT_ROOT / "src" / "optimize_budget.py",
    ),
    (
        "Comparison with simple rankings",
        PROJECT_ROOT / "src" / "compare_baselines.py",
    ),
    (
        "Rho and eta sensitivity",
        PROJECT_ROOT / "src" / "sensitivity_rho_eta.py",
    ),
    (
        "Figures and presentation table",
        PROJECT_ROOT / "src" / "generate_figures.py",
    ),
    (
        "Report figures (Spanish)",
        PROJECT_ROOT / "src" / "report_figures.py",
    ),
]


def run_command(
    label: str,
    command: list[str],
) -> float:
    """Execute one command and stop the pipeline if it fails."""
    print("\n" + "=" * 72)
    print(f"STEP: {label}")
    print("=" * 72)
    print("Command:", " ".join(map(str, command)))

    started = time.perf_counter()

    subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True,
    )

    elapsed = time.perf_counter() - started
    print(f"Completed in {elapsed:.2f} seconds.")

    return elapsed


def validate_pipeline_files() -> None:
    """Confirm that the expected final outputs were generated."""
    expected_files = [
        PROJECT_ROOT
        / "data"
        / "processed"
        / "toi_photometric_scored.csv",
        PROJECT_ROOT
        / "data"
        / "processed"
        / "photometric_weight_sensitivity.csv",
        PROJECT_ROOT
        / "data"
        / "processed"
        / "integrated_candidates.csv",
        PROJECT_ROOT
        / "results"
        / "prioritized_candidates.csv",
        PROJECT_ROOT
        / "results"
        / "budget_summary.csv",
        PROJECT_ROOT
        / "results"
        / "top_candidates_1000h.csv",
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
        PROJECT_ROOT / "results" / "tables" / "baseline_comparison.csv",
        PROJECT_ROOT / "results" / "tables" / "baseline_selections.csv",
        PROJECT_ROOT / "results" / "tables" / "rho_sensitivity_summary.csv",
        PROJECT_ROOT / "results" / "tables" / "portfolio_rho_eta_sensitivity.csv",
        PROJECT_ROOT / "results" / "figures" / "report" / "figura_1_profundidad_vs_tmag.png",
        PROJECT_ROOT / "results" / "figures" / "report" / "figura_2_sensibilidad_pesos.png",
        PROJECT_ROOT / "results" / "figures" / "report" / "figura_3_utilidad_acumulada.png",
    ]

    missing = [
        path.relative_to(PROJECT_ROOT)
        for path in expected_files
        if not path.exists() or path.stat().st_size == 0
    ]

    if missing:
        formatted = "\n".join(
            f"- {path}"
            for path in missing
        )
        raise FileNotFoundError(
            "Pipeline outputs are missing or empty:\n"
            f"{formatted}"
        )

    print("\nValidated final output files:")
    for path in expected_files:
        relative = path.relative_to(PROJECT_ROOT)
        print(f"- {relative}")


def main() -> None:
    """Execute all modules, validate outputs, and run tests."""
    print("TESS candidate-prioritization pipeline")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Python executable: {sys.executable}")

    total_started = time.perf_counter()
    durations = []

    for label, script in PIPELINE_STEPS:
        if not script.exists():
            raise FileNotFoundError(
                f"Pipeline module not found: {script}"
            )

        duration = run_command(
            label,
            [sys.executable, str(script)],
        )
        durations.append((label, duration))

    validate_pipeline_files()

    test_duration = run_command(
        "Automated test suite",
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
        ],
    )
    durations.append(("Automated test suite", test_duration))

    total_elapsed = time.perf_counter() - total_started

    print("\n" + "=" * 72)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 72)

    for label, duration in durations:
        print(f"{label}: {duration:.2f} s")

    print(f"Total elapsed time: {total_elapsed:.2f} s")
    print("All expected outputs exist and all tests passed.")


if __name__ == "__main__":
    main()