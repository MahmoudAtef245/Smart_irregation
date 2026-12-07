# Data in this folder: source, licence and changes

The files in `data/processed/`, `data/splits/` and (untracked) `data/interim/` are **derived** from a third-party dataset. They are redistributed under that dataset's licence, with the attribution below (CC BY 4.0, section 3(a)). The original dataset is **not** included in this repository.

## Source dataset

| Item | Value |
|---|---|
| Title (public record) | *Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation* |
| Title (in our copy's README) | *Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation Field Trial (Arnesano, Apulia, Italy, 2025)* |
| Publisher, version, date | Mendeley Data, **Version 2**, published 14 September 2026 |
| DOI | **10.17632/c837v6p8ph.2**, <https://doi.org/10.17632/c837v6p8ph.2> |
| Contributors (record metadata, in the record's order) | Tommaso Adamo (University of Salento); Lucio Colizzi (University of Bari Aldo Moro); Giovanni Dimauro (University of Bari Aldo Moro); Emanuela Guerriero (University of Salento); Nunzia Lomonte (University of Bari Aldo Moro, ORCID 0009-0009-8391-3959). Copied from the record's public metadata (Mendeley Data public API, `contributors`), retrieved 2026-12-07. The README inside the record (Versions 1 and 2) still has the placeholder "[TO BE COMPLETED — full names, ORCID, affiliation, corresponding author e-mail]". |
| How to cite (dataset) | Adamo, Tommaso; Colizzi, Lucio; Dimauro, Giovanni; Guerriero, Emanuela; Lomonte, Nunzia (2026), “Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation”, Mendeley Data, V2, doi: 10.17632/c837v6p8ph.2. *Constructed from the record metadata* (contributors in the record's order, year of the Version 2 publication, title, publisher, version, DOI) in Mendeley Data's standard citation format, per the reviewer's note. The record's own README still has a placeholder (§8). |
| How to cite (paper) | Adamo, T., Colizzi, L., Dimauro, G., Guerriero, E., Lomonte, N. (2026). Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions. *Smart Agricultural Technology* 15, 102558. https://doi.org/10.1016/j.atech.2026.102558 (journal, volume, article number and DOI as printed on the paper's first page and reference list) |
| Associated publication | Adamo, Colizzi, Dimauro, Guerriero, Lomonte, "Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions", *Smart Agricultural Technology* 15 (2026) 102558. Its data-availability statement (p. 16) cites `10.17632/c837v6p8ph`, with no version number. |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), <https://creativecommons.org/licenses/by/4.0/>, as stated in the dataset README §9 |

**Which version is our copy?** Resolved (R-48, 2026-12-07; `src/data/compare_versions.py`, `reports/tables/phase4_dataset_*.csv`):
- The record lists **Version 1** (published 6 Sept 2026) and **Version 2** (published 14 Sept 2026). Both have the same 31 files: the same file IDs, download URLs and SHA-256.
- **Our copy is byte-identical to both** for all 31 record files. Our copy also has one extra file, `02_processed_data/preprocessed/inspecting.ipynb`, which is not in either record version and is not used by this project.
- Both versions were downloaded to `data/external/mendeley_v{1,2}/` (gitignored), and every file's SHA-256 was verified.
- The "Version: 1.0" label and the date 07/08/2026 are inside the README, which itself is unchanged between record versions. The label therefore does not say which record version a copy came from. Our files are the record's files.

**Site and crops (record's wording).** One season, February–September 2025, at a farm in Arnesano (Lecce, Italy). The five sectors are open-field tomato ×2, potted tomato, zucchini and blueberry. Weather comes from ERA5 reanalysis. The paper calls the site a "multi-sector greenhouse".

**Third-party weather data inside the dataset.** The weather columns come from the Open-Meteo Historical Weather API, which is licensed CC BY 4.0 (<https://open-meteo.com/>). Open-Meteo's data are based on ERA5 reanalysis by ECMWF / the Copernicus Climate Change Service. This credit is passed on as the dataset README asks (§9).

**Gaps in our copy.** The dataset README (§4) lists `LICENSE.txt`, `CITATION.cff` and `file_manifest.csv`, but none of these files is in the copy we received. The licence above is therefore taken from the README text only.

**Before any public release:**
- check the constructed dataset citation against the record page's "Cite this dataset" text;
- confirm that the record still states CC BY 4.0.

## What we changed (CC BY 4.0, section 3(a)(1)(B): indicate modifications)

None of the original files was modified. Every file here was produced by the scripts in `src/`. The changes relative to the dataset are:

1. **Fault rule** (`src/data/faults.py`; DECISIONS D-11, R-04). Moisture readings are removed as sensor artefacts in this order:
   - out-of-range values;
   - values ≤ 0;
   - values below the floor;
   - spikes;
   - isolated drops;
   - flatline tails.
2. **New target.** The moisture reading exactly 24 h (clock time) after each 10-min decision time, replacing the dataset's 24-h row-window mean (R-01).
3. **Corrected units and codes.**
   - The Sector-5 valve flow rate is set to 0.4 L/min, which changes the litres computed for S5.
   - pH and EC error codes are set to missing (R-01).
4. **Built from the merged layer.** Track M is built from the dataset's `02_processed_data/merged/` files, not from its `preprocessed/` files (D-09).
5. **New columns.**
   - Engineered features from past values only (`trackM_eng_sector*.csv`; D-20).
   - Planned water split by time window and by hour (`trackM_wtime_sector*.csv`; D-22).
6. **Split labels** (`data/splits/`): a chronological train / validation / test / dry-down split per sector, with 24-h gaps (R-03).
7. **Model outputs.** Predictions and analysis outputs of this project: `phase1_adamo_test_predictions.csv` and `phase3_*.csv`.

Reports and figures in `reports/` are our own work. They quote numbers and short passages from the associated publication, always with page and table or figure. The paper itself (`p2irre.pdf`) is not in this repository and has never been committed.

## Suggested credit line

> Derived from: Adamo, Tommaso; Colizzi, Lucio; Dimauro, Giovanni; Guerriero, Emanuela; Lomonte, Nunzia (2026), “Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation”, Mendeley Data, V2, doi: 10.17632/c837v6p8ph.2 (CC BY 4.0), associated with Adamo, T., Colizzi, L., Dimauro, G., Guerriero, E., Lomonte, N. (2026). Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions. *Smart Agricultural Technology* 15, 102558. https://doi.org/10.1016/j.atech.2026.102558. Weather data: Open-Meteo (CC BY 4.0), ERA5 / Copernicus Climate Change Service. Modified by the FarmGuard-IS project (AquaGuard Egypt): see `data/README.md`.
