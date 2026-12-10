# PROGRESS LOG

## 2026-11-15 | Session 1 | Project Initiation and Preliminary Design

- Stage: 1, literature review, open.
- Completed: Full project structure, thematic proposal, master documents, research questions, preliminary protocol, and initial literature matrix.
- Files: `README.md`, `PROJECT_MASTER.md`, `PROGRESS_LOG.md`, `DECISION_LOG.md`, `RESEARCH_QUESTIONS.md`, `REFERENCES.md`, `requirements.txt`, `docs/*`, and code/notebook templates.
- Result: An initial reproducible project was established, and the blocking methodological decisions were identified.
- Issues: The observational modality, instrument, scientific utility, cutoff date, and sample have not yet been defined. The literature review is not exhaustive.
- Pending: Expand the literature search and compare the three observational modalities.
- Next step: Build a systematic literature matrix and an observational decision table before downloading data.

## 2026-11-15 | Session 2A | Preparation for TOI Table Acquisition

- Stage: 4A, preparation for controlled exploratory data acquisition.
- Activity: Creation and installation of `src/database.py`.
- Objective: Query the `toi` table from the NASA Exoplanet Archive through TAP and preserve a reproducible tabular snapshot.
- Controls included: Atomic download through a temporary file, validation of minimum required columns, recording of the ADQL query, UTC timestamp, dimensions, Python version, and SHA-256 checksum.
- Prepared query: `SELECT * FROM toi ORDER BY toi`.
- Expected products: Raw CSV file, TAP schema, JSON manifest, and acquisition report.
- Status: The program was installed and syntactically validated; execution remained pending.
- Restriction: Do not download light curves from MAST yet.
- Reason for restriction: The observational modality, sample size, and required TESS data products had not yet been defined.
- Associated decision: D-004.
- Next step: Run `python src/database.py` and verify the integrity of the resulting snapshot.

## 2026-11-15 | Session 2B | Initial Acquisition of the TOI Table

- Stage: 4A, controlled exploratory acquisition.
- Activity: Execution of `python src/database.py`.
- Source: NASA Exoplanet Archive, `toi` table, accessed through TAP.
- UTC retrieval time: `2026-11-16T04:18:25.931332+00:00`.
- Local execution time: `2026-11-15 23:18:25 UTC-05:00`.
- Result: The download was completed and validated.
- Records: 8,175.
- Columns: 91.
- Raw file: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`.
- Size: 5,056,662 bytes.
- Raw-file SHA-256: `40c823cc4a4fc9ac65fa4046b29f97528c97f9ce350d2aa9491a9e282e665b78`.
- Schema file: `data/metadata/toi_schema_20261116T041825Z.csv`.
- Schema SHA-256: `2564e043f1af604bc9b50199c4d10a432fe4e8b331ea8c8a5e82d6ba4987875`.
- Manifest: `data/metadata/toi_manifest_20261116T041825Z.json`.
- Report: `results/reports/toi_ingestion_20261116T041825Z.txt`.
- Protection: The raw CSV was marked as read-only using `attrib +R`.
- Problems during download: None.
- Limitation: This is a current, mutable snapshot and does not constitute a historical reconstruction.
- Pending: Audit the schema, units, missing values, TFOP disposition, duplicates, and physical ranges.
- Next step: Conduct a non-destructive audit of the TOI snapshot.

## 2026-11-15 | Session 2C | Preparation of the TOI Audit

- Stage: 4B, non-destructive audit.
- Activity: Creation and installation of `src/data_cleaning.py`.
- Controls included: SHA-256 verification, missing-value analysis, dispositions, duplicates, parameter coverage, and elementary physical-range checks.
- Status: The script was installed and remained pending execution.
- Limitation: The audit measures integrity and coverage. It does not yet establish eligibility, scientific utility, or observational cost.
- Next step: Run `python src/data_cleaning.py` and review the results before defining any filters.

## 2026-11-15 | Session 2D | Execution of the Non-Destructive TOI Audit

- Stage: 4B, audit of integrity, coverage, and basic consistency.
- Activity: Execution of `python src/data_cleaning.py`.
- File analyzed: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`.
- Integrity: SHA-256 was verified against the manifest before analysis.
- Result: The audit was completed with `ok` status.
- Records analyzed: 8,175.
- Columns analyzed: 91.
- Disposition column detected: `tfopwg_disp`.
- Repeated identifier groups: 263.
- Elementary physical-range flags: 0.
- Report: `results/reports/toi_quality_report.md`.
- Tables generated: Column audit, missing values, dispositions, duplicates, parameter coverage, and physical-range flags.
- Provisional interpretation: Repeated identifiers must not be removed automatically. Shared TICs group multiple TOI records associated with the same star, but this grouping does not, by itself, constitute evidence of a confirmed multi-planet system.
- Limitation: Zero elementary flags do not imply complete astrophysical validity.
- Pending: Interpret dispositions, coverage, and the nature of the 263 repeated identifier groups.
- Next step: Determine which variables and observational modalities have sufficient data coverage.

## 2026-11-16 | Session 2E | Audit of Repeated Identifiers

- Stage: 4B, non-destructive audit.
- Repeated TOI groups: 0.
- Shared TICs: 263.
- Records within shared TIC groups: 603.
- Additional records after the first TOI associated with each TIC: 340.
- Unique TICs calculated for the snapshot: 7,835 (`8,175 - 340`).
- Fraction of records belonging to shared TIC groups: 7.38% (`603 / 8,175`).
- Result: No duplicated TOI identifiers were found.
- Interpretation: Shared TICs may represent multiple signals associated with the same star and must not be removed.
- Associated decision: D-006.
- Next step: Formalize the observational modality and define the temporal horizon for ephemeris-refinement utility.

## 2026-11-16 | Session 2F | Audit and Validation of Ephemeris Uncertainties

- Stage: 4B, numerical audit of uncertainties.
- File analyzed: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`.
- Rows analyzed: 8,175.
- Units verified through the TAP schema:
  - `pl_orbper`, `pl_orbpererr1`, and `pl_orbpererr2`: days.
  - `pl_tranmid`: BJD.
  - `pl_tranmiderr1` and `pl_tranmiderr2`: days.
  - `pl_trandurh`, `pl_trandurherr1`, and `pl_trandurherr2`: hours.
- Orbital-period range: 0.152076 to 1,837.8897313 days.
- Transit-epoch range: 2,457,925.865418 to 2,461,155.798189 BJD.
- Transit-duration range: 0.101 to 30.0156194 hours.
- Available period-error pairs: 8,038.
- Available epoch-error pairs: 8,162.
- Available duration-error pairs: 8,150.
- Confirmed sign convention: `err1` is positive and `err2` is negative for every available value.
- Available zero-valued uncertainties: 0 for period, epoch, and duration.
- Symmetry flags:
  - `pl_orbpersymerr = 1` for all 8,175 records.
  - `pl_tranmidsymerr = 1` for all 8,175 records.
  - `pl_trandurhsymerr = 1` for all 8,175 records.
- Numerical validation:
  - Period: 8,038 pairs compared, with 0 discrepancies.
  - Epoch: 8,162 pairs compared, with 0 discrepancies.
  - Duration: 8,150 pairs compared, with 0 discrepancies.
  - Maximum absolute difference for all three parameters: 0.0.
- Result: The available uncertainties are symmetric in magnitude.
- Approved rule: `sigma = (abs(err1) + abs(err2)) / 2`.
- Observed equivalence: `sigma = abs(err1) = abs(err2)`.
- Covariance: No explicit covariance or correlation columns between the period and epoch were found in the TOI schema.
- Caution: The absence of a covariance column does not demonstrate that the physical covariance equals zero.
- Reference scenario: `rho = 0`, explicitly labeled as an approximation resulting from unavailable covariance.
- Planned sensitivity values: `rho = -0.9, -0.5, 0, 0.5, 0.9`.
- Validation script: `tests/verify_error_symmetry.py`.
- Associated decision: D-009.
- Next step: Implement ephemeris-uncertainty propagation at horizons of 1, 3, and 5 years.

## 2026-11-16 | Session 2G | Provisional Definition of the Observational Modality and Ephemeris Horizons

- Stage: 3, provisional observational design and preparation for Stage 5A.
- Provisional modality selected: Follow-up photometry focused on transit recovery and ephemeris refinement.
- Evidence: High coverage of orbital period, epoch, duration, transit depth, TESS magnitude, and period and epoch uncertainties.
- Provisional scientific outcome: Characterize the degradation of transit-timing precision toward future dates.
- Adopted model: `T_N = T_0 + N P`.
- General propagation: `var(T_N) = var(T_0) + N^2 var(P) + 2 N cov(T_0,P)`.
- Initial horizons: 1, 3, and 5 years from the reference date.
- Reference date: `2026-11-16T04:18:25.931332+00:00`.
- Covariance: Not explicitly available in the TOI table.
- Baseline scenario: `rho = 0`, labeled as an approximation rather than a demonstrated physical assumption.
- Planned sensitivity analysis: `rho = -0.9, -0.5, 0, 0.5, 0.9`.
- Associated decisions: D-007 and D-008.
- Status: Provisional modality. The instrumental scenario still needed to be defined before calculating observational benefit and cost.
- Next step: Create `src/uncertainty.py` to propagate the ephemerides without constructing a ranking.

## 2026-11-23 | Session 3A | Environment Preparation for Ephemeris Propagation

- Stage: 5A, preparation of the uncertainty model.
- Environment: `tess-prioritization`.
- Python: 3.11.18.
- Dependency installed: `astropy==8.0.3`.
- Dependencies installed automatically:
  - `numpy==2.4.6`
  - `astropy-iers-data==0.2026.11.23.0.35.53`
  - `pyerfa==2.0.1.5`
  - `PyYAML==6.0.4`
- Verification: `python -c "import astropy; print(astropy.__version__)"` returned `8.0.3`.
- Result: The environment was prepared to handle dates and time scales in the ephemeris module.
- Caution: A UTC date converted to JD must not be interpreted as BJD_TDB without documenting the time scale, target coordinates, and barycentric correction.
- Next step: Implement and test `src/uncertainty.py`.

## 2026-11-23 | Session 3B | Initial Propagation of Ephemeris Uncertainty

- Stage: 5A, temporal-uncertainty modeling.
- Script executed: `src/uncertainty.py`.
- Source file: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`.
- Integrity: The SHA-256 checksum was verified before processing.
- Source records: 8,175.
- Eligible records: 8,038 (98.32%).
- Excluded records: 137 (1.68%).
- Reasons for exclusion:
  - Missing orbital period: 109.
  - Missing or non-positive orbital-period uncertainty: 137.
  - Missing or non-positive epoch uncertainty: 13.
- Note: Exclusion reasons may overlap and must not be summed to calculate the number of excluded records.
- Reference scenario: `rho = 0`, used because explicit covariance is unavailable.
- Sensitivity values calculated: `rho = -0.9, -0.5, 0, 0.5, 0.9`.
- One-year horizon:
  - Median: 0.2297916478 hours.
  - P95: 14.0528311632 hours.
  - Maximum: 166.8670800478 hours.
- Three-year horizon:
  - Median: 0.3055054439 hours.
  - P95: 18.1120154248 hours.
  - Maximum: 205.2123376160 hours.
- Five-year horizon:
  - Median: 0.3795125566 hours.
  - P95: 22.3998909786 hours.
  - Maximum: 243.5576022476 hours.
- Cycle-boundary-sensitive cases: 55 at one year, 71 at three years, and 61 at five years, for a total of 187 flags.
- Result: Temporal uncertainty increases with the horizon and exhibits an asymmetric distribution with a tail of strongly degraded ephemerides.
- Limitation: The horizons are expressed in JD_TDB and do not yet include a target- and observatory-specific BJD correction.
- Files generated:
  - `data/processed/toi_ephemeris_cohort.csv`
  - `results/tables/ephemeris_parameter_audit.csv`
  - `results/tables/ephemeris_exclusion_reasons.csv`
  - `results/tables/ephemeris_horizon_summary.csv`
  - `results/reports/ephemeris_model_report.md`
  - `results/reports/ephemeris_run_manifest.json`
- Next step: Validate the model invariants and analyze sensitivity to `rho` before defining utility or ranking.

## 2026-11-23 | Session 3C | Formal Validation of the Ephemeris Model

- Stage: 5A, computational validation.
- Tool: `pytest==9.2.0`.
- File: `tests/test_ephemeris_model.py`.
- Tests collected: 27.
- Result: 27 tests passed, 0 failed, in 2.09 seconds.
- Controls: Row accounting, eligibility, exclusions, cycles, predicted times, propagation for five `rho` values, monotonicity, cycle boundaries, and independence from disposition.
- Conclusion: The ephemeris model was validated for continued development.
- Next step: Define and apply a reference instrumental model and a temporal coverage-cost model.

## 2026-11-30 | Session 3D | Initial Temporal Coverage-Cost Modeling

- Stage: 6A, temporal observational-cost modeling.
- Script executed: `src/observational_cost.py`.
- Source file: `data/processed/toi_ephemeris_cohort.csv`.
- Instrument scenario: `LCO_1M_SINISTRO_REFERENCE_V1`.
- Cost equation: `C = duration + 2 k sigma_midtime + baseline_before + baseline_after + setup`.
- Baseline assumptions:
  - Timing-window multiplier: `k = 3`.
  - Pre-transit baseline: 1.0 hour.
  - Post-transit baseline: 1.0 hour.
  - Acquisition and setup: 0.25 hours.
  - Ephemeris-correlation reference scenario: `rho = 0`.
- Source records: 8,175.
- Cost-eligible records: 8,034.
- Excluded records: 141.
- Exclusion reasons:
  - Ineligible ephemerides: 137.
  - Missing transit duration: 4.
- One-year horizon:
  - Median coverage: 7.007 hours.
  - P95 coverage: 89.487 hours.
  - Maximum coverage: 1,007.927 hours.
- Three-year horizon:
  - Median coverage: 7.472 hours.
  - P95 coverage: 113.696 hours.
  - Maximum coverage: 1,237.999 hours.
- Five-year horizon:
  - Median coverage: 7.932 hours.
  - P95 coverage: 139.122 hours.
  - Maximum coverage: 1,468.071 hours.
- Sensitivity analysis: 81 combinations across horizon, timing-window multiplier, baseline duration, and setup overhead.
- Result: temporal coverage requirements increase with forecasting horizon and exhibit a long upper tail.
- Interpretation constraint: temporal coverage cost is not equivalent to detectability, astronomical visibility, scientific utility, or final priority.
- Files generated:
  - `data/processed/toi_observational_cost.csv`
  - `results/tables/coverage_cost_summary.csv`
  - `results/tables/coverage_feasibility_flags.csv`
  - `results/tables/coverage_sensitivity_summary.csv`
  - `results/tables/coverage_exclusion_reasons.csv`
  - `results/reports/observational_cost_report.md`
  - `results/reports/observational_cost_manifest.json`
- Next step: validate the temporal coverage-cost model computationally.

## 2026-11-30 | Session 3E | Formal Validation of the Observational-Cost Model

- Stage: 6A, computational validation of temporal coverage cost.
- Tool: `pytest==9.2.0`.
- File tested: `tests/test_observational_cost.py`.
- Tests collected: 15.
- Primary result: 15 tests passed, 0 failed, and 0 errors in 1.14 seconds.
- Control repetition: An earlier execution produced 15 passed tests in 1.38 seconds.
- Environment: Python 3.11.18 in `tess-prioritization`.
- Controls validated:
  - Preservation of all 8,175 rows.
  - 8,034 eligible records.
  - 141 excluded records.
  - 137 exclusions caused by ineligible ephemerides.
  - 4 exclusions caused by missing transit duration.
  - Cost equation at 1-, 3-, and 5-year horizons.
  - Monotonicity for timing windows of \(1\sigma\), \(2\sigma\), and \(3\sigma\).
  - Adjustments for efficiencies of 0.5, 0.7, and 0.9.
  - Non-decreasing cost with increasing horizon.
  - Coverage categories and totals.
  - 81 sensitivity-analysis combinations.
  - Explicit restriction that coverage cost is not equivalent to detectability or priority.
- Conclusion: The temporal coverage-cost model was validated.
- Limitation: SNR, photometric noise, saturation, visibility, sky background, seeing, airmass, lunar conditions, scintillation, and comparison-star availability have not yet been modeled.
- Next step: Implement a photometric detectability model before selecting a sample for MAST.

## 2026-11-30 | Session 3F | Audit of Photometric Detectability Inputs

- Stage: 6B, preparation of the photometric detectability model.
- Source file: `data/raw/nasa_exoplanet_archive/toi_20261116T041825Z.csv`.
- Rows analyzed: 8,175.
- Transit-depth unit: parts per million.
- Transit-depth coverage: 8,175 records.
- Transit-depth uncertainty coverage: 8,166 records; 9 missing.
- Transit-depth range: 24.5834929 to 767,910.313098 ppm.
- TESS-magnitude coverage: 8,175 records.
- TESS-magnitude range: 4.6278 to 18.8086.
- Coordinate coverage: 8,175 valid RA and Dec pairs.
- RA range: 0.08468 to 359.941195 degrees.
- Dec range: -89.471513 to 89.086923 degrees.
- Transit-depth error pairs compared: 8,166; discrepancies: 0.
- TESS-magnitude error pairs compared: 8,175; discrepancies: 0.
- Maximum absolute error-pair difference: 0.0 for both variables.
- Approved depth conversion: `depth_fraction = pl_trandep / 1e6`.
- Approved uncertainty conversion: `sigma_depth_fraction = sigma_depth_ppm / 1e6`.
- Missing depth uncertainties will not be imputed in the uncertainty-aware cohort.
- Limitation: TESS magnitude has not yet been converted to an instrumental electron rate because a documented photometric calibration is still required.
- Validation script: `tests/verify_detectability_inputs.py`.
- Next step: define a documented magnitude-to-count-rate calibration and a complete photometric-noise budget.

## 2026-12-02 | Session 3G | Pilot Query of the TESS Input Catalog

- Stage: 6B, preparation of the photometric calibration and detectability model.
- Query method: official MAST HTTP API.
- Service: `Mast.Catalogs.Filtered.Tic.Rows`.
- Pilot target: TOI 1000.01, TIC 50365310.
- Returned rows: 1.
- Purpose: audit the availability of multiband photometry and stellar parameters without downloading light curves or the full TIC.
- Available pilot photometry:
  - `Bmag = 9.639`, `e_Bmag = 0.045`;
  - `Vmag = 9.602`, `e_Vmag = 0.004`;
  - `Jmag = 9.443`, `e_Jmag = 0.021`;
  - `Hmag = 9.503`, `e_Hmag = 0.024`;
  - `Kmag = 9.441`, `e_Kmag = 0.021`;
  - `GAIAmag = 9.61202`, `e_GAIAmag = 0.000444`;
  - `Tmag = 9.604`, `e_Tmag = 0.0133`.
- Stellar temperature: `Teff = 10249 ± 264.712 K`.
- Missing pilot photometry: `gmag`, `rmag`, `imag`, and `zmag`.
- Result: the TIC provides useful multiband data, but Sloan-like photometry required for a direct Sinistro i-band calibration is not guaranteed.
- Limitation: one TIC is insufficient to estimate catalog-wide photometric coverage.
- Technical note: the official HTTP API was used because Windows App Control blocked an Astropy compiled extension required by `astroquery.mast`.
- Next step: construct a small stratified TIC pilot sample and quantify photometric-field coverage before deciding on the ground-based transformation model.

## 2026-12-02 | Session 3H | Stratified TIC Photometric-Coverage Pilot

- Stage: 6B, photometric-calibration preparation.
- Query method: official MAST HTTP API.
- Service: `Mast.Catalogs.Filtered.Tic.Rows`.
- Requested unique TICs: 45.
- Successful queries: 45.
- Failed queries: 0.
- Selection design: deterministic stratification by TESS magnitude, effective temperature, transit depth, hemisphere, and shared-TIC status.
- No light curves were downloaded.
- Visible coverage results:
  - `Jmag`: 45/45, 100%;
  - `Hmag`: 45/45, 100%;
  - `Kmag`: 45/45, 100%;
  - `Teff`: 45/45, 100%;
  - `ebv`: 44/45, 97.78%;
  - `contratio`: 42/45, 93.33%;
  - `numcont`: 42/45, 93.33%;
  - `zmag`: 6/45, 13.33%.
- Result: near-infrared photometry and effective temperature have high coverage, while Sloan-like photometry is not guaranteed.
- Limitation: the stratified pilot measures field availability across deliberately selected strata and must not be interpreted as an unbiased estimate of full-catalog coverage.
- Output table: `results/tables/tic_photometry_coverage.csv`.
- Report: `results/reports/tic_stratified_pilot_report.md`.
- Next step: inspect optical-band coverage and select the ground-based calibration pathway.

## 2026-12-04 | Session 3I | Audit of Stellar Class and Metallicity for Photometric Transformation

- Stage: 6B, evaluation of published photometric-transformation applicability.
- Pilot file: `data/metadata/tic_stratified_pilot_20261204T222405Z.csv`.
- Pilot size: 45 unique TIC hosts.
- Surface-gravity coverage:
  - `logg` available: 43/45, 95.56%.
  - `logg` missing: 2/45, 4.44%.
- Descriptive gravity classes:
  - high-gravity candidates: 40;
  - intermediate-gravity candidates: 3;
  - missing surface gravity: 2;
  - low-gravity candidates: 0.
- Joint color-domain and high-gravity candidates: 33/45, 73.33%.
- Metallicity coverage:
  - `MH` available: 6/45, 13.33%;
  - `MH` missing: 39/45, 86.67%;
  - `e_MH` available: 6/45;
  - `e_MH` missing: 39/45.
- Available metallicity range: -0.19 to +0.328235 dex.
- Metallicity categories: 6 metal-rich and 39 with missing metallicity.
- Result: the audited metallicity-dependent transformation cannot serve as the sole primary calibration.
- Interpretation: the transformation remains usable as a partial benchmark for stars satisfying its color, gravity, extinction, and metallicity requirements.
- Data-quality correction: the earlier zero-coverage result for stellar parameters was an extraction artifact because the first pilot CSV did not retain the TIC stellar-parameter columns.
- Associated decision: D-013.
- Next step: implement a TESS-domain detectability baseline and define explicit model-based ground-photometry scenarios.

## 2026-12-04 | Session 3J | Photometric Dataset Construction and Quality Audit

- Created `data/processed/toi_photometric_clean.csv` with 8,175 TOI records and 16 columns.
- Confirmed complete availability of `st_tmag` and `pl_trandep`: 8,175/8,175 records.
- Converted transit depth from ppm to fractional and percentage representations.
- Quality results: 0 duplicate TOIs and 0 invalid photometric records.
- Flagged 2 records above 500,000 ppm without deleting or clipping them.
- Confirmed both extreme records have `pl_trandeplim = 0`.
- Modeling decision: Use `log10(1 + transit_depth_ppm)` and robust scaling rather than linear raw depth.
- Next step: Implement and verify the first reproducible photometric utility score using transit depth and TESS magnitude.

## 2026-12-05 | Session 3K | Sensitivity, Integration, and Budget Optimization

- Generated `data/processed/photometric_weight_sensitivity.csv` for 8,175 TOI candidates.
- Evaluated three photometric-weight scenarios: brightness 75% / depth 25%, balanced 50% / 50%, and depth 75% / brightness 25%.
- Observed substantial rank sensitivity, including a Spearman correlation of -0.1532 between the brightness-dominant and depth-dominant scenarios.
- Integrated photometric scores with `data/processed/toi_observational_cost.csv`.
- Matched 8,175 of 8,175 TOI records with no unmatched identifiers.
- Identified 8,034 candidates with valid positive H1 resource costs.
- Generated `data/processed/integrated_candidates.csv`.
- Implemented budget-constrained greedy selection for 500, 1,000, and 2,000 resource-hour scenarios.
- Generated `results/prioritized_candidates.csv` and `results/budget_summary.csv`.
- Verified that all three selections remain within their respective budgets.
- Strengthened non-finite input validation in `minmax_scale()`.
- Automated test suite result: 54 tests passed.
- Next step: Add integration tests, generate final figures and tables, and assemble the complete one-command pipeline.

## 2026-12-05 | Session 3L | Integration Test Suite

- Added `tests/test_integration.py` with 9 integration tests.
- Verified preservation of all 8,175 TOI candidates.
- Verified unique TOI identifiers and complete observational-cost matching.
- Confirmed 8,034 valid H1 resource costs and 141 non-eligible records.
- Verified positive finite costs and finite utility-per-hour ratios.
- Verified TOI normalization and invalid-identifier rejection.
- Complete automated test suite result: 63 tests passed.
- Next step: Generate final figures and presentation tables automatically.

## 2026-12-05 | Session 3M | Final Figures and Presentation Table

- Implemented `src/generate_figures.py`.
- Generated `results/figures/01_depth_vs_tmag.png` at 300 dpi.
- Generated `results/figures/02_weight_rank_comparison.png` at 300 dpi.
- Generated `results/figures/03_cumulative_utility.png` at 300 dpi.
- Generated `results/top_candidates_1000h.csv` with the first 25 candidates from the central 1,000-hour scenario.
- Confirmed successful creation of all presentation outputs.
- Next step: Create and validate the one-command pipeline runner.

## 2026-12-05 | Session 3N | Complete Automated Pipeline

- Implemented `src/run_pipeline.py`.
- Automated photometric scoring, weight sensitivity, cost integration, budget optimization, figure generation, and automated testing.
- Validated nine expected output files as present and non-empty.
- Regenerated all analytical and presentation outputs successfully.
- Complete automated test suite passed.
- Full pipeline completed successfully in approximately 14.11 seconds.
- Added `results/pipeline_execution_log.txt` as reproducibility evidence.
- Next step: Perform the final output audit and close the technical implementation.

## 2026-12-05 | Session 3O | Final Technical Audit and Program Completion

- Implemented `src/final_audit.py`.
- Verified that all required datasets, result tables, figures, and execution evidence exist and are non-empty.
- Confirmed 8,175 unique integrated TOI candidates and complete cost-table matching.
- Confirmed 8,034 candidates with valid H1 resource costs.
- Verified that the 500, 1,000, and 2,000-hour scenarios remain within their respective limits.
- Verified unique selected TOI identifiers in every budget scenario.
- Confirmed the presentation table contains 25 unique candidates.
- Confirmed successful pipeline completion and passing automated tests from the saved execution log.
- Generated `results/final_audit.txt`.
- Final technical status: all audit checks passed.
- Program implementation status: 100% complete.
- Remaining work: written report and final presentation.
## 2026-12-10 | Session 3P | Report Reproducibility Completion

- Added `src/build_photometric_dataset.py`, which regenerates `data/processed/toi_photometric_clean.csv` from the raw snapshot; the output is identical to the existing file.
- Added `src/compare_baselines.py`: optimizer versus deepest-transit, brightest-star and highest-utility rankings under the same budgets and filling rule; ties broken by lower cost and TOI. Reproduces the report comparison table exactly.
- Added `src/sensitivity_rho_eta.py`: transit-time uncertainty and one-night feasibility for rho in {-0.9, -0.5, 0, 0.5, 0.9}, and optimizer portfolios rebuilt for each rho and for eta in {0.5, 0.7, 0.9}.
- Added `src/report_figures.py` to generate the three Spanish report figures.
- Added `tests/test_baselines.py` (22 tests). Complete suite: 85 tests passed.
- Updated `src/run_pipeline.py`, `README.md` and `requirements.txt`.
- Verified that the two extreme-depth TOIs are neither the minimum nor the maximum utility, so min-max normalization is unchanged whether or not they are excluded.
- Next step: publish the repository and insert its link in the written report.
