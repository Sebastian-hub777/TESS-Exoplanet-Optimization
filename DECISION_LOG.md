# DECISION LOG

## D-001 | 2026-11-15 | Freeze Empirical Development

- Decision: Do not download TOI/MAST data or implement optimization algorithms before defining the observational objective.
- Rationale: Scientific utility and observational cost cannot be physically interpreted without specifying the follow-up modality, scientific outcome, and instrumental scenario.
- Alternatives considered:
  - Begin with a generic scoring function.
  - Implement NSGA-II directly.
  - Download light curves for all TOIs.
- Alternatives rejected: All the alternatives above were rejected because they would introduce a risk of arbitrariness, unnecessary resource consumption, and objective functions lacking a clear physical interpretation.
- Evidence: The scientific proposal requires the telescope type, observational modality, and actual observational objective to be defined first.
- Consequence: The cost-modeling, optimization, and large-scale MAST download stages remain blocked until the observational design has been established.
- Review condition: This decision may be lifted once a provisional observational modality, a measurable scientific outcome, and a documented instrumental scenario are available.

## D-002 | 2026-11-15 | Separate Detectability, Scientific Utility, and Cost

- Decision: Treat detectability, scientific utility, and observational cost as separate constructs.
- Rationale: A signal that is easy to detect does not necessarily provide greater scientific value, while a scientifically valuable observation may have a high observational cost.
- Alternatives considered:
  - Combine all variables into a single score.
  - Assign subjective weights from the beginning.
- Alternatives rejected: A premature aggregate score would conceal conflicts among objectives and could depend on arbitrary weighting choices.
- Evidence: The research question requires balancing detectability, uncertainty, and a limited observational budget.
- Consequence: Each objective must have its own definition, unit, provenance, assumptions, scale, and sensitivity analysis.
- Implication for optimization: The objectives will initially remain separate, and a Pareto front will be analyzed before applying any final selection rule.

## D-003 | 2026-11-15 | Require Temporal Validation

- Decision: Use cutoff dates and reconstruct the information that was available at each historical point in time.
- Rationale: This is necessary to prevent data leakage, retrospective bias, and the use of parameters that were updated after the decision being simulated.
- Alternatives considered:
  - Use the current catalog snapshot directly to simulate historical rankings.
  - Treat the current disposition as a label that was available in the past.
- Alternatives rejected: Both alternatives would result in temporally contaminated validation.
- Evidence: The TOI table is mutable, and its parameters and dispositions may change as additional observations become available.
- Consequence: The current catalog may be used for auditing, methodological development, and contemporary ranking, but it does not represent a historical snapshot by itself.
- Future requirement: Identify sources, exports, or records with verifiable timestamps before conducting retrospective validation.
- Remaining risk: The availability of complete historical snapshots has not yet been confirmed.

## D-004 | 2026-11-15 | Authorize an Exploratory TOI Snapshot, but Not Large-Scale Light-Curve Downloads

- Decision: Download a complete copy of the `toi` table from the NASA Exoplanet Archive and preserve it as a raw, immutable snapshot.
- Rationale: The TOI table has a manageable size and enables an audit of coverage, units, uncertainties, missing values, and consistency before defining the scientific sample.
- Alternatives considered:
  - Immediately download TESS light curves from MAST for every TOI.
  - Query only a manually selected subset of candidates.
- Alternatives rejected:
  - A general light-curve download would involve multiple sectors and data products per candidate, producing a data volume that is not yet justified.
  - Manual preselection could introduce bias before the catalog structure is understood.
- Evidence: The NASA Exoplanet Archive provides the `toi` table through TAP/API, while MAST contains different TESS data products that should be requested only for a scientifically justified sample.
- Provenance control: Record the UTC retrieval time, ADQL query, schema, units, number of rows and columns, Python version, and SHA-256 checksum.
- Protection: The raw file must not be modified or overwritten. Any transformation must be stored under `data/processed`.
- Temporal limitation: The `toi` table is mutable and does not, by itself, represent the information available at earlier dates.
- Consequence: The complete tabular TOI download is authorized, while MAST light-curve downloads are postponed until the observational modality, inclusion criteria, and sample size have been defined.

## D-005 | 2026-11-15 | Audit Before Filtering

- Decision: First perform a non-destructive audit of the 8,175 rows and 91 columns.
- Rationale: Inclusion and exclusion criteria must be based on actual data coverage, units, uncertainties, missing values, and data consistency.
- Alternatives considered:
  - Immediately filter by the `PC` disposition.
  - Remove every incomplete row.
  - Retain only records with complete radii and radius uncertainties.
- Alternatives rejected:
  - The current disposition may incorporate information obtained later.
  - Removing incomplete rows could favor candidates that have already received more observational attention.
  - Requiring complete radii would reduce the cohort before the observational modality has been defined.
- Evidence: The audit showed unequal coverage across ephemerides, planetary and stellar radii, and stellar uncertainties.
- Consequence: No final sample or ranking exists yet.
- Filtering condition: Every filtering criterion must have a physical, statistical, or observational justification and must be recorded before it is applied.

## D-006 | 2026-11-16 | Preserve Multiple TOIs per TIC

- Decision: Do not deduplicate the table using the TIC identifier.
- Evidence:
  - Repeated TOI groups: 0.
  - Shared TICs: 263.
  - TOI records within shared TIC groups: 603.
  - Additional records after the first TOI associated with each TIC: 340.
- Interpretation: A shared TIC groups multiple TOI records associated with the same star, but it does not, by itself, constitute evidence of a confirmed multi-planet system.
- Alternatives considered:
  - Retain only one row per TIC.
  - Select the TOI with the greatest transit depth for each star.
- Alternatives rejected: Both alternatives would remove distinct signals and destroy potentially useful information about multiple systems and shared observational costs.
- Scientific rationale: The TOI is the unit of signal and prioritization, whereas the TIC identifies the host star or cataloged source.
- Methodological consequence: The TOI will be the primary prioritization unit, while the TIC will serve as a grouping variable.
- Future extension: Evaluate shared costs at the stellar level when one observation may provide information about multiple TOIs.
- Restriction: Shared TIC groups must not be described as “confirmed multi-planet systems” without additional evidence.

## D-007 | 2026-11-16 | Adopt a Provisional Primary Observational Modality

- Decision: Provisionally adopt follow-up photometry focused on transit recovery and ephemeris refinement.
- Coverage evidence:
  - Transit epoch: 8,175 of 8,175 records.
  - Transit-epoch uncertainties: 8,162 of 8,175 records.
  - Orbital period: 8,066 of 8,175 records.
  - Orbital-period uncertainties: 8,038 of 8,175 records.
  - Transit duration: 8,171 of 8,175 records.
  - Transit depth: 8,175 of 8,175 records.
  - TESS magnitude: 8,175 of 8,175 records.
- Alternatives considered:
  - Reconnaissance spectroscopy.
  - Radial-velocity follow-up.
  - Photometry focused exclusively on transit depth.
- Rationale: The selected modality has high coverage of the required parameters and makes it possible to define a quantifiable degradation in temporal precision.
- Limitations:
  - An instrument has not yet been defined.
  - The covariance between epoch and period is not explicitly available.
  - Ground-based transit recoverability has not yet been modeled.
- Consequence: The next model will quantify ephemeris degradation, not the benefit of a subsequent observation or a final priority.
- Status: Provisional.
- Confirmation condition: Define a physically reasonable instrumental scenario and complete a focused literature review on ephemeris refinement.

## D-008 | 2026-11-16 | Adopt Initial Ephemeris-Analysis Horizons

- Decision: Initially evaluate horizons of 1, 3, and 5 years from the reference date of the TOI snapshot.
- Reference date: `2026-11-16T04:18:25.931332+00:00`.
- Rationale: Avoid making the analysis depend on a single arbitrary future date and measure the temporal stability of the results.
- Initial model: `T_N = T_0 + N P`.
- General propagation: `var(T_N) = var(T_0) + N^2 var(P) + 2 N cov(T_0,P)`.
- Alternatives considered:
  - Use a single horizon.
  - Select a date associated with a future mission that has not yet been defined.
  - Use a fixed number of cycles for all candidates.
- Alternatives rejected:
  - A single horizon could produce rankings that depend on an arbitrary date.
  - An undefined future mission would introduce an unsupported external justification.
  - A fixed number of cycles does not represent the same elapsed time for candidates with different orbital periods.
- Limitation: The horizons are analytical scenarios and do not yet constitute approved observing dates.
- Covariance: Covariance is not explicitly available in the TOI table.
- Consequence: Any calculation using `rho = 0` will be labeled as a reference scenario and accompanied by sensitivity analysis.
- Planned sensitivity values: `rho = -0.9, -0.5, 0, 0.5, 0.9`.

## D-009 | 2026-11-16 | Treat Symmetric Ephemeris Uncertainties

- Decision: Preserve the original `err1` and `err2` fields and derive a positive uncertainty magnitude for the period, epoch, and duration.
- Structural evidence:
  - `err1` is positive for every available value.
  - `err2` is negative for every available value.
  - No available uncertainties equal to zero were found.
  - `pl_orbpersymerr`, `pl_tranmidsymerr`, and `pl_trandurhsymerr` equal 1 in all 8,175 rows.
- Numerical validation:
  - Period: 8,038 pairs compared, with 0 discrepancies.
  - Epoch: 8,162 pairs compared, with 0 discrepancies.
  - Duration: 8,150 pairs compared, with 0 discrepancies.
  - Maximum absolute difference: 0.0.
- Approved rule: `sigma = (abs(err1) + abs(err2)) / 2`.
- Observed equivalence: `sigma = abs(err1) = abs(err2)`.
- Alternatives considered:
  - Use only `err1`.
  - Directly use `(err1 + err2) / 2`.
  - Impute missing uncertainties.
- Alternatives rejected:
  - Using only one column without validation would omit the symmetry check.
  - Averaging the signed values would produce zero for symmetric errors.
  - Imputation would introduce unobserved information.
- Missing data: Missing uncertainties will not be imputed in the primary cohort.
- Preservation: The original columns will remain unchanged. Derived magnitudes will be stored only under `data/processed`.
- Covariance: The TOI table does not provide an explicit covariance or correlation column between period and epoch.
- Reference scenario: `rho = 0` is identified as an approximation resulting from unavailable covariance, not as a physical claim.
- Reproducible test: `tests/verify_error_symmetry.py`.
- Consequence: Implementation of ephemeris propagation using the validated uncertainty rule is authorized.

## D-010 | 2026-11-23 | Adopt a Reference Photometric Instrument Scenario

- Decision: Use the Las Cumbres Observatory 1-meter telescope class with the Sinistro camera in `central_2k_2x2` mode as the initial benchmark.
- Status: Reference scenario only. This decision does not imply access to the telescope, allocated observing time, or guaranteed observational precision.
- Objective: Model follow-up photometry for transit recovery and ephemeris refinement.
- Official instrumental evidence:
  - Effective field of view: 13 × 13 arcmin.
  - Binned pixel scale: 0.778 arcsec per pixel.
  - Readout overhead: less than 9 seconds.
  - Typical read noise: 8 electrons.
  - Approximate effective full-well capacity: 340,000 electrons.
  - Filters with flat-field support in fast mode: `up`, `gp`, `rp`, `ip`, `zp`, and `w`.
- Study assumptions:
  - One hour of baseline before the transit.
  - One hour of baseline after the transit.
  - 0.25 hours for acquisition and setup.
  - A timing window of plus or minus \(3\sigma\).
  - Exposure times to evaluate: 30, 60, 90, and 120 seconds.
  - Weather-efficiency scenarios: 0.5, 0.7, and 0.9.
- Initial cost model: Transit duration plus the timing window, pre-transit and post-transit baselines, and setup time.
- Limitations: SNR, sky background, seeing, airmass, lunar conditions, scintillation, saturation, comparison-star availability, and site-specific visibility have not yet been modeled.
- Currency risk: Sinistro cameras are expected to be replaced during 2026–2027. The scenario will therefore be retained as a documented reference benchmark.
- Consequence: Calculation of temporal coverage cost is authorized, but the result must not be described as feasibility, utility, or priority.

## D-011 | 2026-11-30 | Separate TESS-Space and Ground-Based Photometric Calibration

- Decision: Maintain separate calibrations for TESS-space photometry and ground-based Sinistro photometry.
- Rationale: TESS magnitude belongs to the broad TESS bandpass and cannot be inserted directly into a ground-based Sinistro i-band zero-point equation.
- TESS reference relation: `flux_e_per_s = 10 ** ((20.44 - Tmag) / 2.5)`.
- Interpretation of the TESS relation: the resulting count rate applies to the TESS instrument and may be used for a TESS-domain baseline and later MAST validation.
- Ground-based relation: use a Sinistro filter-specific zero point together with atmospheric extinction, airmass, and an appropriate stellar color term.
- Initial ground-based reference filter: Sloan/Pan-STARRS `ip`, subject to color availability, saturation, and comparison-star analysis.
- Prohibited shortcut: do not treat `st_tmag` as if it were directly equivalent to ground-based `i'`.
- Required information: identify catalog magnitudes, stellar colors, or effective temperatures suitable for estimating the required ground-based bandpass transformation.
- Consequence: the detectability model will produce separate TESS-domain and ground-based outputs and will label calibration assumptions explicitly.

## D-012 | 2026-12-02 | Adopt a Multiband Ground-Based Photometric Calibration Pathway

- Decision: Use a documented multiband transformation as the primary pathway for estimating a ground-based reference magnitude compatible with the Sinistro scenario.
- Evidence: A deterministic stratified pilot of 45 unique TIC hosts returned 45 successful queries and 0 failures.
- Pilot coverage:
  - `Tmag` and `e_Tmag`: 45/45, 100%.
  - `GAIAmag` and `e_GAIAmag`: 45/45, 100%.
  - `Bmag` and `e_Bmag`: 45/45, 100%.
  - `Vmag` and `e_Vmag`: 45/45, 100%.
  - `Jmag`, `Hmag`, and `Kmag`: 45/45, 100%.
  - `Teff` and `e_Teff`: 45/45, 100%.
  - `ebv`: 44/45, 97.78%.
  - `umag`, `gmag`, `rmag`, `imag`, and `zmag`: 6/45, 13.33% each.
- Direct-calibration pathway rejected: direct Sloan `r'-i'` calibration cannot serve as the primary method because the required Sloan-like fields have only 13.33% coverage in the stratified pilot.
- Prohibited shortcut: `Tmag` must not be treated as directly equivalent to ground-based `i'`.
- Primary calibration inputs: Johnson `B` and `V`, Gaia magnitude, 2MASS `J`, `H`, and `K`, effective temperature, and extinction information when available.
- TESS-domain baseline: retain the TESS count-rate relation as a separate space-based reference and do not use it as a Sinistro electron-rate calibration.
- Required methodological control: every adopted transformation must cite its source, valid color and temperature domain, residual scatter, photometric system, and extinction assumptions.
- Uncertainty requirement: transformation scatter and input-photometry uncertainties must be propagated into the derived ground-based magnitude or electron-rate estimate.
- Missing-data rule: no synthetic Sloan magnitude will be assigned without an explicitly documented transformation or model-based scenario.
- Status: provisional until a suitable published transformation is selected and its applicability to the TOI population is audited.
- Consequence: implementation of absolute ground-based SNR remains blocked until the transformation and its uncertainty model are documented.

## D-013 | 2026-12-04 | Reject a Metallicity-Dependent Transformation as the Sole Primary Calibration

- Decision: Do not use the metallicity-dependent Bilir et al. transformation as the sole primary calibration for the ground-based detectability model.
- Evidence from the 45-TIC stratified pilot:
  - Color-domain eligibility: 35/45, 77.78%.
  - Joint color-domain and high-gravity eligibility: 33/45, 73.33%.
  - TIC metallicity availability: 6/45, 13.33%.
  - Missing TIC metallicity: 39/45, 86.67%.
  - Available metallicity range: -0.19 to +0.328235 dex.
  - All six available metallicities fall in the metal-rich category used by the audited transformation.
- Rationale: applying metallicity-specific coefficients to the full pilot would require assigning unobserved metallicities to 39 of 45 stars.
- Prohibited shortcut: missing metallicities must not be silently replaced with solar metallicity in the primary analysis.
- Partial benchmark: the published transformation may be evaluated only for stars that satisfy its color, luminosity-class, extinction, and metallicity requirements.
- Primary catalog-wide pathway: use separate TESS-domain and model-based ground-domain detectability scenarios.
- TESS-domain baseline: use catalog Tmag and transit depth without treating the resulting TESS count rate as a Sinistro count rate.
- Ground-domain pathway: use effective temperature, surface gravity, extinction, and explicit metallicity scenarios when measured metallicity is unavailable.
- Metallicity sensitivity scenarios: evaluate at least a metal-poor, solar, and metal-rich case rather than assigning a single hidden value.
- Uncertainty requirement: label observed metallicity separately from assumed metallicity scenarios and propagate the calibration spread.
- Consequence: absolute ground-based SNR remains provisional until the model-based spectral calibration and its uncertainty are documented and validated.

## D-014 | 2026-12-04 | Retain and Flag Extreme Transit Depths

- Decision: Retain all 8,175 TOI records and flag transit depths greater than 500,000 ppm instead of deleting or clipping them.
- Evidence: The photometric audit found 0 duplicate TOIs, 0 invalid photometric records, and 2 extreme-depth records: TOI-7388.01 at 767,910.313098 ppm and TOI-2438.01 at 504,062.379922 ppm.
- Limit status: Both extreme records have `pl_trandeplim = 0`, so the catalog represents them as regular measurements rather than limits.
- Modeling consequence: Raw transit depth must not enter the prioritization score linearly. Use `log10(1 + transit_depth_ppm)` followed by robust scaling to limit leverage while preserving candidate ordering.
- Restriction: The extreme-depth flag is a quality-control indicator, not evidence that a candidate is planetary or scientifically invalid.
- Unit convention: `pl_trandep` is stored as transit depth in ppm; derived fraction and percent columns are calculated as `ppm / 1e6` and `ppm / 1e4`.

## D-015 | 2026-12-05 | Budget-Constrained Candidate Selection

- Decision: Use a reproducible greedy benefit-to-cost heuristic as the baseline method for selecting TOI candidates under observational-resource budgets.
- Eligible population: 8,034 of 8,175 TOI candidates have valid positive H1 resource costs under the 50% efficiency scenario.
- Utility: Photometric utility is min-max normalized to the interval [0, 1] before calculating utility per resource hour.
- Cost: The baseline observational cost is `h1y_resource_hours_eff50`.
- Budgets: Evaluate 500, 1,000, and 2,000 resource-hour scenarios.
- Results:
  - 500 hours: 65 candidates selected, 499.7290 hours used.
  - 1,000 hours: 127 candidates selected, 999.8167 hours used.
  - 2,000 hours: 244 candidates selected, 1,999.4857 hours used.
- Validation: All scenarios remain within budget, and selected TOI identifiers are unique within each scenario.
- Limitation: The greedy procedure is a transparent baseline heuristic and does not guarantee the globally optimal 0-1 knapsack solution.
- Safety rule: Missing, non-finite, zero, or negative resource costs are excluded from optimization but retained in the integrated dataset for traceability.