# Errata

Known errors in committed files that are **not edited in place**: the files are earlier deliverables, or code and tests read them. Each entry gives the correct value and its source. Where a later document already uses the correct value, it is named.

## E-1. Paper Fig. 5, sector 4: Excess and Saturation swapped

| | Excess | Saturation |
|---|---|---|
| **Correct (paper Fig. 5, p. 10)** | **5.0 %** | **4.9 %** |
| Wrong value in the files below | 4.9 % | 5.0 % |

- **Files with the wrong values** (Phase 0):
  - `configs/audit.yaml`, key `paper_fig5_class_pct`, sector 4 (`Excess: 4.9, Saturation: 5.0`);
  - `reports/tables/00_class_distribution_vs_paper.csv`, row `4, paper Fig. 5 (p. 10)`;
  - `reports/figures/00_class_distribution_vs_paper.png`, which is drawn from those values.
- **Why they are not edited:** code reads them (`src/data/audit.py`, `src/evaluation/phase7_review72.py`), so an edit would change code inputs.
- **Source of the correct values:** the figure image embedded in `p2irre.pdf`, page 10 (1480 × 764 px, extracted without re-rendering). The "5.0%" leader line ends on the slice the legend labels Excess, the "4.9%" leader line on Saturation. Decision P7-D22 (`reports/PHASE7_DECISIONS.md`); confirmed by the member at Checkpoint 8.1 (P8-D21).
- **Already correct in:** the comparison document `reports/academic_docs/01_Original_Paper_vs_Our_Best_Findings.docx` (Table 9) and every Phase 7 and Phase 8 text.
- **Effect on conclusions:** none. The sector 4 Saturation comparison becomes 4.9 % (paper) vs 0.1 % (published file). The largest class-share gap in `DATA_AUDIT.md` (sector 3 Optimal, 21.7 percentage points) is unchanged.

## E-2. Comparison document: wrong section cited for the clock-time experiment

- **Where:** `reports/academic_docs/01_Original_Paper_vs_Our_Best_Findings.docx` (commit `8935afb`), Table 13 (evidence map), row "Selection-effect check; qualitative clock-time-target limitation".
- **Wrong:** it cites `reports/REPORT.md` §11.
- **Correct:** the clock-time target with the chronological split is reported in `reports/REPORT.md` **§6** (P8-D15).
- **Why not edited:** the document is a pre-Phase 7 deliverable.

## E-3. `data/README.md` says `data/interim/` is untracked

- **Where:** `data/README.md`, first paragraph: "(untracked) `data/interim/`".
- **Correct:** `.gitignore` excludes `data/interim/`, but the run records under `data/interim/phase4/`, `data/interim/phase7/` and `data/interim/phase8/` (task records, prediction files and logs) were committed on purpose, with `git add -f`. They are derived from the CC BY 4.0 dataset like `data/processed/`, and `data/README.md` covers their attribution.
- **Not edited:** outside the approved fix. The same error in `README.md` (the "Not in git" sentence of the repository map) was corrected; that was the one approved README edit.

## E-4. `README.md`: outdated note on the dataset credit line

- **Where:** `README.md`, licence paragraph: "The dataset README's contributor list and DOI were still placeholders in our copy; complete the credit line with them before any public release."
- **Correct:** the credit line is complete in `data/README.md`:
  - DOI 10.17632/c837v6p8ph.2;
  - contributors from the Mendeley Data record metadata;
  - CC BY 4.0;
  - the dataset and paper citations.

  The sentence is true of the dataset's own README, but the completion it asks for has been done.
- **Not edited:** outside the approved fix.
