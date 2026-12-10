# PROJECT MASTER

## Project Status

The project is currently in the transition from **Stage 6: Detectability and Scientific-Utility Modeling** to the development of a photometric detectability model.

The following components have been completed:

- Reproducible project structure and documentation system.
- Dedicated Conda environment.
- Programmatic acquisition of the NASA Exoplanet Archive TOI table.
- Preservation and checksum verification of the raw TOI snapshot.
- Non-destructive catalog-quality audit.
- Audit of missing values, units, dispositions, identifiers, and elementary physical ranges.
- Validation of symmetric period, epoch, and duration uncertainties.
- Ephemeris-uncertainty propagation at 1-, 3-, and 5-year horizons.
- Sensitivity analysis for unknown period–epoch correlation.
- Automated validation of the ephemeris model.
- Definition of a reference photometric instrumental scenario.
- Temporal observational-coverage cost model.
- Sensitivity analysis of coverage cost.
- Automated validation of the observational-cost model.

No final candidate ranking has been produced.

No TESS light curves have yet been downloaded from MAST because the detectability model and the scientifically justified validation sample remain pending.

## Working Title

*Physics-Constrained Multiobjective Optimization of TESS Exoplanet Follow-Up Prioritization Using Transit Sensitivity and Observational Uncertainty*

## Primary Research Question

Which TESS candidates should be prioritized for follow-up observations when observing time is limited and the relevant candidate parameters are uncertain?

## Current Scientific Scope

The project aims to develop and retrospectively validate a reproducible framework for prioritizing TESS Objects of Interest under observational-budget constraints.

The current provisional observational modality is:

> Ground-based follow-up photometry focused on transit recovery and ephemeris refinement.

The framework will keep the following components conceptually and mathematically separate:

1. Ephemeris degradation.
2. Transit detectability.
3. Expected scientific benefit.
4. Observational coverage cost.
5. Astronomical visibility.
6. Final multiobjective selection under a limited observing-time budget.

The current models quantify ephemeris degradation and temporal coverage cost. Detectability, expected post-observation benefit, visibility, and final prioritization remain under development.

## Data Sources

### NASA Exoplanet Archive

The current TOI snapshot was retrieved programmatically through TAP using:

```sql
SELECT *
FROM toi
ORDER BY toi