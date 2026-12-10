# Instrument model

## Status

Version 1 is a **reference scenario**, not an assertion of telescope access, awarded observing time, or achieved precision.

## Scientific objective

The primary provisional mode is seeing-limited time-series photometry for transit recovery and ephemeris refinement. This maps to TFOP SG1, which includes improved light curves, ephemerides, and transit-timing measurements for suitable candidates.

## Reference facility

The benchmark uses the Las Cumbres Observatory 1-m telescope class with the Sinistro fast-cadence `central_2k_2x2` readout mode. Official instrument values are stored separately from study assumptions in `config/instrument_lco_1m_sinistro_reference.json`.

### Official values retained

- Aperture class: 1.0 m.
- Fast-mode field of view: 13 x 13 arcmin.
- Binned pixel scale: 0.778 arcsec pixel^-1.
- Readout overhead: less than 9 s; 9 s is used as a conservative upper bound.
- Typical read noise: 8 electrons.
- Effective binned full well: approximately 340,000 electrons.
- Flat-field-supported filters in fast mode: up, gp, rp, ip, zp, w.
- Fast mode is recommended for time series with exposures shorter than roughly 60-120 s when enough comparison stars are present.

## Study assumptions requiring sensitivity analysis

These are not published instrument specifications:

- One hour of baseline before ingress.
- One hour of baseline after egress.
- 0.25 h per visit for acquisition and setup.
- A 3-sigma timing window around the predicted midpoint.
- Exposure-time grid of 30, 60, 90, and 120 s.
- Weather/duty-efficiency scenarios of 0.5, 0.7, and 0.9.
- `ip` as an initial reference filter, subject to target color, saturation, extinction, and comparison-star tests.

## Cost model, version 1

For candidate i at horizon h:

C_i,h = D_i + 2 k sigma_T,i,h + B_pre + B_post + O,

where:

- C is requested wall-clock time in hours;
- D is catalog transit duration in hours;
- sigma_T is propagated midpoint uncertainty in hours;
- k=3 is the timing-window multiplier;
- B_pre=B_post=1 h are baseline assumptions;
- O=0.25 h is setup/acquisition overhead.

This is a **coverage-time model**, not yet a detectability model. A large timing uncertainty increases cost and can make a scientifically interesting target operationally infeasible.

## Remaining blocks before target ranking

1. Model photon, sky, read, dark, scintillation, and saturation terms.
2. Define airmass, altitude, Sun, Moon, and site visibility constraints.
3. Require enough unsaturated comparison stars in the selected field.
4. Estimate per-exposure and transit-level SNR for a grid of exposure times.
5. Define the expected reduction in timing uncertainty after a successful recovery.
6. Compare this 1-m reference with at least one smaller-aperture scenario.
7. Account for the announced 2026/2027 Sinistro replacement in interpretation and reproducibility notes.

## Decision gate

No MAST bulk download and no final ranking are authorized from this document alone. The next computational step is to apply only the coverage-time equation to the existing ephemeris cohort, label all terms as assumptions or catalog observations, and perform sensitivity analysis. Detectability must be added before calling a target feasible.
