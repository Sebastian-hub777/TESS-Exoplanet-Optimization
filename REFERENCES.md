# REFERENCES

> Verified seed bibliography. The complete literature matrix and critical assessment are maintained in `docs/02_literature_review.md`.

1. Guerrero, N. M., et al. (2021). “The TESS Objects of Interest Catalog from the TESS Prime Mission.” *The Astrophysical Journal Supplement Series*, 254, 39. DOI: [10.3847/1538-4365/abefe1](https://doi.org/10.3847/1538-4365/abefe1).
   - Scientific relevance: Provides the TOI catalog, describes the candidate-identification and vetting process, and characterizes the initial candidate population.
   - Use in this project: Supports the definition of the candidate population, catalog provenance, TOI terminology, and interpretation of the TESS candidate-selection process.

2. Fortenbach, C. D., & Dressing, C. D. (2020). “A Framework for Optimizing Exoplanet Target Selection for the James Webb Space Telescope.” *Publications of the Astronomical Society of the Pacific*. DOI: [10.1088/1538-3873/ab70da](https://doi.org/10.1088/1538-3873/ab70da).
   - Scientific relevance: Develops a framework for exoplanet target optimization under limited observing time and examines sensitivity to instrumental and astrophysical assumptions.
   - Use in this project: Provides a methodological precedent for constrained target selection, explicit observing-time costs, and robustness analysis under alternative instrumental assumptions.

3. Keithly, D. R., Savransky, D., Garrett, D., & Delacroix, C. (2018). “Scheduling and Target Selection Optimization for Exoplanet Imaging Spacecraft.” *Proceedings of SPIE*, 10698. DOI: [10.1117/12.2311717](https://doi.org/10.1117/12.2311717).
   - Scientific relevance: Integrates scientific reward, observational cost, target selection, and scheduling, with performance evaluation through Monte Carlo simulations.
   - Use in this project: Provides a transferable methodological framework for combining utility, cost, scheduling constraints, and uncertainty-aware validation.

## Official Data and Technical Documentation

4. NASA Exoplanet Archive. “Using the Table Access Protocol.” Available at: [https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html).
   - Resource type: Official technical documentation.
   - Scientific relevance: Documents programmatic access through TAP, ADQL query construction, response formats, and archive-table access.
   - Use in this project: Supports the reproducible acquisition of the `toi` table, schema inspection, query documentation, and provenance control.
   - Access note: The exactunder `data/metadata/`.

5. Mikulski Archive for Space Telescopes. “TESS Mission Archive.” Available at: [https://archive.stsci.edu/missions-and-data/tess](https://archive.stsci.edu/missions-and-data/tess).
   - Resource type: Official mission archive.
   - Scientific relevance: Provides access to TESS light curves, target-pixel files, full-frame images, data-validation products, and associated mission documentation.
   - Use in this project: Intended as the source for selected TESS light curves and pixel-level products after the detectability model and validation sample have been defined.
   - Current status: No large-scale MAST download has been performed.
