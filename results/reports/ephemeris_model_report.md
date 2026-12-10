# Ephemeris uncertainty model report

- Generated: `2026-11-23T01:41:48.795656-05:00`
- Raw file: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`
- SHA-256 verified: `40c823cc4a4fc9ac65fa4046b29f97528c97f9ce350d2aa9491a9e282e665b78`
- Source rows: **8175**
- Eligible rows: **8038**
- Excluded rows: **137**

## Model

`T_N = T_0 + N P`

`var(T_N) = var(T_0) + N^2 var(P) + 2 N rho sigma_T0 sigma_P`

`rho=0` is a reference scenario because covariance is unavailable, not a measured physical value.

## Time-scale limitation

Horizon instants are converted from UTC to JD_TDB with Astropy. They are not target-specific BJD_TDB values because no observer/target light-travel correction is applied. Candidates within 0.01 day of a cycle boundary are flagged for later source-specific verification.

## Horizon summaries

- 1 y: median sigma=0.229792 h; p95=14.0528 h; max=166.867 h; boundary flags=55.
- 3 y: median sigma=0.305505 h; p95=18.112 h; max=205.212 h; boundary flags=71.
- 5 y: median sigma=0.379513 h; p95=22.3999 h; max=243.558 h; boundary flags=61.

## Interpretation constraint

Ephemeris degradation is not yet scientific utility, observability, cost, or a final ranking.
