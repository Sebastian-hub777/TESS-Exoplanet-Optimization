# RESEARCH QUESTIONS

## Primary Research Question

Which TESS candidates should be prioritized for follow-up observations to maximize a clearly defined scientific benefit under a limited observing-time budget and uncertainty in their measured parameters?

## Secondary Research Questions

1. How does candidate prioritization change when parameter uncertainties and available covariance information are propagated explicitly?

2. Under which conditions does the linear approximation for transit-depth uncertainty become inadequate, requiring asymmetric propagation, Monte Carlo simulation, or a more complete transit model?

3. Which follow-up modality allows scientific utility and observational cost to be defined and validated most reliably using open data: ground-based photometry, reconnaissance spectroscopy, radial-velocity follow-up, or ephemeris refinement?

4. What advantage does a Pareto-based multiobjective framework provide over conventional rankings based on transit depth, TESS magnitude, transit signal-to-noise ratio, observational cost, or weighted aggregate scores?

5. Does the performance advantage of the proposed framework remain robust under changes in instrumental assumptions, observing-time budgets, uncertainty models, correlation scenarios, and historical cutoff dates?

## Current Modality-Specific Research Questions

6. How rapidly does the predicted transit-time uncertainty of each eligible TOI increase at 1-, 3-, and 5-year forecasting horizons?

7. How sensitive is propagated transit-time uncertainty to the unavailable covariance between orbital period and reference transit epoch?

8. What fraction of the current TOI population retains sufficiently constrained ephemerides for continuous ground-based transit coverage under the reference instrumental scenario?

9. How does the required temporal coverage cost change with the timing-window multiplier, pre-transit and post-transit baselines, setup overhead, and operational-efficiency assumptions?

10. Which candidates combine meaningful ephemeris degradation with observational coverage requirements that remain operationally manageable?

11. How does preserving multiple TOIs associated with the same TIC affect candidate-level prioritization and the potential modeling of shared stellar-level observing costs?

## Detectability Research Questions

12. Under the reference 1-meter photometric scenario, which TOIs are expected to produce a measurable transit signal after accounting for transit depth, stellar brightness, exposure time, instrumental noise, sky background, scintillation, and saturation?

13. How sensitive is transit detectability to exposure time, filter selection, seeing, airmass, atmospheric transmission, and the availability of suitable comparison stars?

14. How should catalog-based detectability estimates be calibrated or validated using selected TESS light curves and, where available, ground-based follow-up photometry?

15. Which candidates are ephemeris-degraded but not practically detectable, and which candidates are readily detectable but offer limited scientific benefit from an additional observation?

## Scientific-Utility Research Questions

16. What measurable scientific result should define the benefit of a successful follow-up observation: reduction in future transit-time uncertainty, recovery of a previously degraded ephemeris, improvement in transit-depth precision, or another explicitly defined outcome?

17. How can the expected reduction in transit-time uncertainty after an additional observation be estimated without assuming the observation is always successful?

18. How should observation-success probability, detectability, weather losses, and timing-window coverage be incorporated into expected scientific utility?

19. Does expected scientific benefit per hour provide a more useful decision criterion than transit depth, TESS magnitude, nominal SNR, or ephemeris uncertainty considered separately?

## Optimization Research Questions

20. What candidate set lies on the Pareto front when maximizing detectability and expected scientific benefit while minimizing observational cost?

21. How stable is the Pareto front under alternative instrumental configurations, uncertainty assumptions, correlation scenarios, and observing-time budgets?

22. Does NSGA-II provide a material advantage over exact discrete optimization, greedy benefit-per-hour selection, or conventional weighted scoring for this candidate-selection problem?

23. Under a fixed observing-time budget \(B\), which binary candidate selection

\[
z_i \in \{0,1\}
\]

maximizes total expected scientific utility

\[
\max \sum_i U_i z_i
\]

subject to

\[
\sum_i C_i z_i \leq B?
\]

24. How should shared costs be represented when multiple TOIs are associated with the same TIC and a single stellar observation may provide information about more than one candidate?

## Validation Research Questions

25. Can the proposed prioritization framework outperform conventional rankings in leakage-free retrospective validation?

26. How do Precision@k, Recall@k, expected benefit per hour, regret, Pareto hypervolume, and ranking stability behave under historical cutoff dates?

27. Which validation outcome is scientifically appropriate for the selected follow-up modality, and why should later planetary confirmation not automatically be treated as evidence of successful ephemeris-refinement prioritization?

28. How sensitive are validation results to changes in the candidate-eligibility criteria, missing-data treatment, historical information availability, and definition of observational success?

29. Does the proposed method remain advantageous when tested on multiple temporal cohorts rather than a single catalog snapshot?

## Current Working Questions

The immediate research questions for the next project phase are:

1. What physically justified photometric-noise model should be used for the reference 1-meter telescope scenario?

2. Which required noise terms can be supported by official instrumental documentation, and which must be introduced as explicit study assumptions?

3. What detection threshold should define a recoverable transit for the initial analysis?

4. How should saturation, sky background, scintillation, seeing, and comparison-star availability be represented before selecting a sample for MAST?

5. What sample size is sufficient for the first light-curve validation experiment without introducing unmanaged data volume or selection bias?