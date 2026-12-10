# Observational coverage-cost report

- Generated UTC: `2026-11-23T19:29:10.837831+00:00`
- Scenario: `LCO_1M_SINISTRO_REFERENCE_V1`
- Source rows: **8175**
- Cost-eligible rows: **8034**
- Excluded rows: **141**

## Base equation

`C = duration + 2*k*sigma_midtime + baseline_before + baseline_after + setup`

Base assumptions: k=3, baselines=1+1 h, setup=0.25 h, rho=0 ephemeris scenario.

## Results

- 1 y: median=7.007 h; p95=89.49 h; max=1008 h; <=8 h=4804.
- 3 y: median=7.472 h; p95=113.7 h; max=1238 h; <=8 h=4426.
- 5 y: median=7.932 h; p95=139.1 h; max=1468 h; <=8 h=4065.

## Interpretation constraint

This is a continuous coverage-time requirement, not detectability, astronomical visibility, scheduling feasibility, scientific utility, or final priority.
Weather efficiency resource hours are scenario adjustments, not additional physical transit duration.
