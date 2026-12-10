"""Generate the three figures of the written report (Spanish labels).

Outputs (300 dpi):
- results/figures/report/figura_1_profundidad_vs_tmag.png
- results/figures/report/figura_2_sensibilidad_pesos.png
- results/figures/report/figura_3_utilidad_acumulada.png

Figure 3 uses results/tables/baseline_selections.csv, so run
src/compare_baselines.py first.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PHOTOMETRIC_FILE = ROOT / "data/processed/toi_photometric_scored.csv"
SENSITIVITY_FILE = ROOT / "data/processed/photometric_weight_sensitivity.csv"
SELECTIONS_FILE = ROOT / "results/tables/baseline_selections.csv"
OUTPUT_DIR = ROOT / "results/figures/report"

plt.rcParams.update({"font.family": "serif", "font.size": 11})


def save(name: str) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"Created: {path.relative_to(ROOT)}")


def figure_1(photometric: pd.DataFrame) -> None:
    regular = photometric.loc[~photometric["depth_extreme_flag"].eq(True)]
    extreme = photometric.loc[photometric["depth_extreme_flag"].eq(True)]
    plt.figure(figsize=(8.4, 5.0))
    plt.scatter(regular["st_tmag"], regular["transit_depth_ppm"], s=6, alpha=0.35,
                color="#2878B5", edgecolors="none", label="Candidatos regulares")
    plt.scatter(extreme["st_tmag"], extreme["transit_depth_ppm"], s=55, color="#D9534F",
                edgecolors="black", linewidths=0.6, zorder=3, label="Profundidad > 500,000 ppm")
    plt.yscale("log")
    plt.xlabel("Magnitud TESS (Tmag)")
    plt.ylabel("Profundidad del tránsito (ppm, escala logarítmica)")
    plt.title("Profundidad del tránsito y magnitud TESS de los candidatos TOI")
    plt.grid(True, which="both", alpha=0.2)
    plt.legend(loc="upper left")
    save("figura_1_profundidad_vs_tmag.png")


def figure_2(sensitivity: pd.DataFrame) -> None:
    b, m, d = "rank_brightness_75_depth_25", "rank_balanced_50_50", "rank_depth_75_brightness_25"
    plt.figure(figsize=(8.4, 5.2))
    points = plt.scatter(sensitivity[b], sensitivity[d], c=sensitivity[m], cmap="viridis_r",
                         s=6, alpha=0.6, edgecolors="none")
    top = max(sensitivity[b].max(), sensitivity[d].max())
    plt.plot([1, top], [1, top], linestyle="--", linewidth=1.0, color="#D9534F", label="Ranking idéntico")
    bar = plt.colorbar(points)
    bar.set_label("Posición en el escenario balanceado 50/50")
    plt.xlabel("Posición: brillo 75 % / profundidad 25 %")
    plt.ylabel("Posición: profundidad 75 % / brillo 25 %")
    plt.title("Sensibilidad de la posición de cada candidato a los pesos de la utilidad")
    plt.grid(alpha=0.2)
    plt.legend(loc="upper right")
    save("figura_2_sensibilidad_pesos.png")


def figure_3(selections: pd.DataFrame) -> None:
    styles = {
        "optimizador": ("Optimizador (utilidad/hora)", "#D1495B", 3.0),
        "mayor_utilidad": ("Mayor utilidad, sin costo", "#2E86AB", 1.8),
        "mayor_profundidad": ("Mayor profundidad", "#8D99AE", 1.8),
        "mayor_brillo": ("Mayor brillo (Tmag menor)", "#EDAE49", 1.8),
    }
    curves = selections.loc[selections["budget_hours"].eq(2000.0)]
    plt.figure(figsize=(8.4, 5.0))
    for strategy, (label, color, width) in styles.items():
        curve = curves.loc[curves["strategy"].eq(strategy)].sort_values("selection_order")
        x = [0.0] + curve["cumulative_resource_hours"].tolist()
        y = [0.0] + curve["cumulative_normalized_utility"].tolist()
        plt.plot(x, y, color=color, linewidth=width, label=label)
    for budget in (500, 1000, 2000):
        plt.axvline(budget, color="black", linestyle=":", linewidth=0.9)
        plt.text(budget - 15, 2, f"{budget:,} h", rotation=90, ha="right", va="bottom", fontsize=8)
    plt.xlabel("Horas de recurso acumuladas (horizonte de 1 año, η = 50 %)")
    plt.ylabel("Utilidad normalizada acumulada")
    plt.title("Utilidad acumulada según la estrategia de selección")
    plt.grid(alpha=0.3)
    plt.legend(loc="upper left")
    save("figura_3_utilidad_acumulada.png")


def main() -> None:
    for path in (PHOTOMETRIC_FILE, SENSITIVITY_FILE, SELECTIONS_FILE):
        if not path.exists():
            raise FileNotFoundError(f"Required input file was not found: {path}")
    figure_1(pd.read_csv(PHOTOMETRIC_FILE))
    figure_2(pd.read_csv(SENSITIVITY_FILE))
    figure_3(pd.read_csv(SELECTIONS_FILE))


if __name__ == "__main__":
    main()
