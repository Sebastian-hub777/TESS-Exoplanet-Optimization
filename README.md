# TESS Prioritization Q1

Proyecto reproducible para priorizar el seguimiento fotométrico terrestre de los Objetos de Interés de TESS (TOI) cuando el tiempo de telescopio es limitado y las efemérides son inciertas.

**Título del informe:** *Physics-Constrained Multiobjective Optimization of TESS Exoplanet Follow-Up Prioritization Using Transit Sensitivity and Observational Uncertainty*

**Pregunta de investigación:** ¿cómo y en qué medida un marco computacional de priorización restringido por la física mejora la eficiencia de selección y la utilidad científica acumulada frente a ordenamientos simples, en la población de candidatos TOI y bajo presupuestos limitados de tiempo observacional?

## Estado

El flujo de trabajo está completo y validado:

1. Descarga de la tabla TOI del NASA Exoplanet Archive (TAP) con manifiesto y firma SHA-256.
2. Auditoría no destructiva del catálogo y verificación de la simetría de incertidumbres.
3. Piloto estratificado de 45 estrellas en el TESS Input Catalog (API de MAST).
4. Propagación de la incertidumbre de efemérides a 1, 3 y 5 años para cinco valores de ρ.
5. Costo temporal de cobertura con un escenario LCO 1 m / Sinistro y su análisis de sensibilidad.
6. Utilidad fotométrica relativa (brillo y profundidad) y su sensibilidad a los pesos.
7. Selección de carteras para 500, 1,000 y 2,000 horas con un algoritmo voraz por utilidad/hora.
8. Comparación con tres rankings simples que ignoran el costo.
9. Sensibilidad de las carteras a ρ y a la eficiencia meteorológica η.
10. Figuras del informe y auditoría técnica final.

Suite de pruebas: **85 pruebas automatizadas, todas aprobadas**.

## Instalación

```bash
conda create -n tess-prioritization python=3.11 pip -y
conda activate tess-prioritization
python -m pip install -r requirements.txt
```

`requirements-lock.txt` registra las versiones exactas con que se validaron la descarga, las efemérides y el costo (Python 3.11.18, Astropy 8.0.3, NumPy 2.4.6, pytest 9.2.0).

## Reproducir los resultados

La instantánea cruda ya está incluida; **no** vuelva a ejecutar `src/database.py`, porque descargaría un catálogo distinto del analizado.

Etapas previas (ya ejecutadas; sus salidas están en `data/processed/` y `results/tables/`):

```bash
python src/data_cleaning.py
python tests/verify_error_symmetry.py
python src/uncertainty.py
python src/observational_cost.py
```

Todo lo demás, con un solo comando (construye la tabla fotométrica, la utilidad, la integración, las carteras, la comparación, la sensibilidad a ρ y η, las figuras y ejecuta las 85 pruebas):

```bash
python src/run_pipeline.py
python src/final_audit.py
```

## Estructura

```text
TESS_Prioritization_Q1/
├── README.md, requirements.txt, requirements-lock.txt
├── PROJECT_MASTER.md, PROGRESS_LOG.md, DECISION_LOG.md, RESEARCH_QUESTIONS.md, REFERENCES.md
├── config/instrument_lco_1m_sinistro_reference.json   escenario instrumental
├── data/
│   ├── raw/nasa_exoplanet_archive/    instantánea TOI inmutable (8,175 × 91)
│   ├── metadata/                      esquema, manifiestos, piloto TIC
│   └── processed/                     cohortes derivadas
├── src/
│   ├── database.py                    descarga TAP + manifiesto + SHA-256
│   ├── data_cleaning.py               auditoría no destructiva
│   ├── uncertainty.py                 propagación de efemérides, Ec. (8)-(9)
│   ├── observational_cost.py          costo de cobertura y sensibilidad, Ec. (10)
│   ├── build_photometric_dataset.py   tabla fotométrica (Tmag, profundidad, banderas)
│   ├── photometric_utility.py         utilidad fotométrica con escalado robusto
│   ├── sensitivity_photometric.py     sensibilidad a los pesos de la utilidad
│   ├── integrate_candidates.py        unión utilidad + costo
│   ├── optimize_budget.py             carteras por utilidad/hora, Ec. (11)-(12)
│   ├── compare_baselines.py           comparación con rankings simples
│   ├── sensitivity_rho_eta.py         sensibilidad a ρ y η
│   ├── generate_figures.py            figuras de trabajo (inglés)
│   ├── report_figures.py              figuras del informe (español)
│   ├── run_pipeline.py                ejecución completa + pruebas
│   └── final_audit.py                 auditoría técnica final
├── tests/                             pruebas pytest y scripts de verificación
├── results/
│   ├── tables/                        tablas del informe y auditorías
│   ├── figures/ y figures/report/     figuras
│   ├── reports/                       reportes y manifiestos por etapa
│   ├── prioritized_candidates.csv     carteras seleccionadas
│   └── budget_summary.csv             resumen por presupuesto
└── docs/, manuscript/, notebooks/     documentación y borradores
```

## Resultados principales

| Presupuesto | Candidatos (optimizador) | Utilidad total | Mejor ranking simple | Inviables a 5 años |
|---:|---:|---:|---:|---:|
| 500 h | 65 | 41.40 | 17.60 | 0 % (frente a 25.8–52.4 %) |
| 1,000 h | 127 | 77.05 | 31.00 | 0 % (frente a 31.4–46.2 %) |
| 2,000 h | 244 | 141.66 | 57.77 | 0 % (frente a 41.7–46.3 %) |

- Mediana de la incertidumbre del tránsito (ρ = 0): 0.23 h a 1 año y 0.38 h a 5 años; percentil 95: 14.05 h y 22.40 h.
- Candidatos que caben en una noche de 8 h: 59.8 % a 1 año y 50.6 % a 5 años.
- Con ρ entre −0.9 y +0.9, la cartera de 1,000 h comparte 121–127 de sus 127 candidatos y su utilidad varía menos de 2 %.

Tablas de origen: `results/budget_summary.csv`, `results/tables/baseline_comparison.csv`, `results/tables/ephemeris_horizon_summary.csv`, `results/tables/coverage_cost_summary.csv`, `results/tables/rho_sensitivity_summary.csv` y `results/tables/portfolio_rho_eta_sensitivity.csv`.

## Limitaciones

- La utilidad depende de pesos sin justificación física independiente (Spearman −0.15 entre esquemas extremos).
- La población no se filtra por disposición: puede incluir falsos positivos o planetas ya confirmados.
- ρ es desconocida; el escenario base usa ρ = 0.
- No se modelan señal-ruido, visibilidad del sitio ni programación nocturna.
- Un único corte del catálogo, sin validación retrospectiva ni curvas de luz de MAST.

## Reglas de reproducibilidad

Los datos crudos nunca se editan; cada producto derivado se genera desde código y conserva identificadores, unidades y motivos de exclusión; cada etapa verifica la firma SHA-256 de la instantánea; las decisiones se registran en `DECISION_LOG.md` y las sesiones en `PROGRESS_LOG.md`.
