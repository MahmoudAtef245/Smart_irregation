# PAPER_EVIDENCE: what the paper may use (Phase 5, P-00)

**Decision P-00 (2026-12-08).** The paper presents **ET-level-F1** (Extra Trees, level target, F1 inputs) and its results on this dataset as a **standalone model**. It makes **no claim of improvement over Adamo et al. (2026)**. That comparison is internal: `reports/SUPERVISOR_COMPARISON.md`.

**Where the numbers come from.**
- The Phase 4 task records (tag `v1.1-trackR`) and the Phase 0 audit, through `src/evaluation/paper_evidence.py`, which writes `reports/tables/p5_*.csv` and `p5_evidence_tables.md`.
- Nothing was trained or re-run for Phase 5.

## Labels

| Label | Meaning |
|---|---|
| **PS** | Paper-safe. May be used as is |
| **PS-L0** | Paper-safe **only** next to the explanation that the 3-day group CV leaks between neighbouring blocks, **with the L1 number beside it** (P-00) |
| **PS-opt** | Paper-safe but optional |
| **SO** | **Supervisor-only.** Never in the paper |
| **MUST** | A disclosure the paper must make whenever it uses PS numbers |

> **Superseded (P-09, 2026-12-09).** P-09 replaces P-00: the methods document now uses L0 (`reports/paper/METHODS_AND_RESULTS.md`), and every L1 number below is labelled superseded (B-02, deferred).
>
> **On hold (B-02, 2026-12-08).** The purge check found that the L1 CV still shares target readings between training and test rows in every fold. Until the member decides how to handle it, **every L1 number below is on hold for the paper.** See `reports/BUG_LOG.md` B-02 and `reports/tables/p5_purge_check.md`.

## 1. Headline (PS)

> Under purged grouped cross-validation (5 folds of 3-day blocks, 5 seeds, hyperparameters tuned by nested CV), ET-level-F1 predicts the published target with MAE **3.138 ± 0.094 % VWC**. This is the unweighted mean over the 5 sectors, mean ± std over 5 seeds; the range over 5 seeds is 3.020 to 3.270. Per sector the MAE runs from **0.700 (S2)** to **9.348 (S3)**, and R² from 0.978 (S2) to −0.151 (S3).

- **Persistence baseline** (current reading, no training), on the same folds: mean MAE 5.156.
- **ET beats persistence** in every sector and every seed, **on the published 144-row window target**. Its skill is 0.295 (S3) to 0.642 (S2).
- **Required wording.** Every "beats persistence" statement must name the target (R-59). Persistence is a weak floor on this window target, so the paper should not present beating it as strong evidence.

## 2. Classification of every result family

| Result | Label | Where |
|---|---|---|
| ET-level-F1 under L1 (purged), every metric, per sector and mean | **PS (headline)** | `p5_et_L1.csv` |
| Persistence under L1, and ET's skill against it | **PS** (with the target named) | `p5_persistence_L1.csv`, `p5_et_skill_L1.csv` |
| ET-level-F1 under L0 (the 3-day group CV as published) | **PS-L0** | `p5_et_L0_vs_L1.csv` |
| Leak size: ET mean MAE 1.353 (L0) → 3.138 (L1), R² 0.952 → 0.724 | **PS-L0**: this *is* the explanation | `p5_et_L0_vs_L1.csv` |
| XGB-level-F1 under L1 (second model) | **PS-opt** | `p5_xgb_L1.csv` |
| ET search space and tuned values | **PS** | `p5_et_hyperparams_L1.csv` |
| Dataset rows, dates, how far the 144-row window drifts from 24 h | **PS** | `p5_dataset.csv` |
| Protocol: folds, groups, seeds, inner CV, 30 trials, purge windows, 66 configurations screened | **PS** | section 4 |
| Screening scores of the 66 configurations (L0, seed 42) | **PS-L0** as absolute MAEs (not as differences from the reproduction); single seed | `phase4_screen_rank.csv` |
| F0 vs F1 for ET (screen only: L0, seed 42, 10 trials) | **PS-L0**, single seed, weak; better left out | `phase4_screen.csv` |
| **Any number of the Adamo reproduction** (Phase 1 or Phase 4, L0 or L1) | **SO** | — |
| **Adamo's Table 3 values**, and any comparison with them ("indicative" included) | **SO** | — |
| Differences against the reproduction, "better in all 5 seeds", sectors won, retained margin | **SO** | `phase4_trackR_paired*`, `_wins`, `_L1_robustness` |
| R-56 Track R verdict; R-37 Track M verdict | **SO** | REPORT §11.8, §6.3 |
| Post hoc screen table (differences against the reproduction) and the XGB tuning-vs-features decomposition | **SO** | `phase4_posthoc_*`, `phase4_4a_xgb_decomposition.csv` |
| Phase 2/3 Track M results (Adamo-type models, M1–M6, the test set) | **SO** for every number and model name. Only the qualitative sentence in §6 item 7 goes in the paper (P-01) | REPORT §6 |
| Findings about the published setup: authors' code, flow rate, class mix vs Fig. 5, target vs the paper's definition | **SO**, except as needed to describe the data (open question 2) | SUPERVISOR_COMPARISON §5 |

## 3. Describing the target (PS, exact wording)

- **What it is.** The published column `target_mean_24h` is the **mean soil moisture (% VWC) over 144 consecutive rows of the published preprocessed file, rows i to i+143, row i included** (DATA_AUDIT §2).
- **Why it is not a 24-h value.** The file is gappy, so these rows are not 24 h of clock time. Row i+144 is exactly 24 h after row i in only 48.3 / 60.1 / 0 / 30.1 / 19.1 % of rows (S1–S5). The median span is 24.0–28.3 h in S1, S2, S4 and S5 and 335.7 h in S3. The 90th percentile is 115–552 h (`p5_dataset.csv`).
- **Required data-description sentence (P-02).** Use it for reproducibility, with no judgement of the source paper: *"In the published preprocessed files the 144-value window is counted in rows of the file, which has gaps after cleaning; row i+144 lies exactly 24 h after row i in 48.3 %, 60.1 %, 0 %, 30.1 % and 19.1 % of the rows of sectors 1 to 5."*
- **Forbidden wording.** Never "24 h forecast", "24-hour-ahead" or "next-day moisture".
- **Suggested wording:** "a 144-row moving-window mean of soil moisture in the published files".
- **Column names.** Avoid `target_mean_24h` and `water_vol_to_24h` in the text, or explain them; they suggest 24 h.
- **Row i is in the window.** The current reading, an input, is 1 of the 144 averaged values. **MUST** be stated.

## 4. Model and protocol facts (PS)

- **Model.** Extra Trees regressor (scikit-learn), one model per sector, level target.
- **Inputs (F0).** These are the published columns, using the dataset's own names:
  - soil moisture, EC and pH at row i;
  - air temperature, humidity, rain, pressure, wind speed and radiation;
  - soil temperature at 0–7 and 7–18 cm;
  - quarter and day period;
  - `water_vol_past_4h`;
  - `water_vol_to_24h`.
- **F1** = F0 + 21 features computed from past values only:
  - moisture lags of 1, 3, 6 and 24 h; differences; 6-h and 24-h means, min and max; 6-h trend;
  - hours since irrigation; water in the past 24 h;
  - hour and day-of-year cycles;
  - 24-h means of temperature, radiation and rain, lagged 1 h.
  
  A unit test checks that changing future values leaves them unchanged.
- **MUST: the planned-water input.** `water_vol_to_24h` is the irrigation volume **planned over the same 144-row window**. It is the decision variable of the source paper's optimisation, not a past measurement. The model is therefore conditional on the planned water.
- **MUST: the weather source.** The weather and soil-temperature columns come from Open-Meteo / ERA5 reanalysis, not from sensors on site (data/README.md).
- **Evaluation.**
  - **Outer CV:** StratifiedGroupKFold, 5 folds; groups = 3-day blocks; strata = the 5 agronomic moisture classes; 5 seeds (42–46).
  - **Nested tuning:** hyperparameters tuned in each outer training fold with a 3-fold inner grouped CV (Optuna TPE, 30 trials, minimising MAE).
  - **L1 purging:** every training row, outer and inner, whose information window overlaps a test row's window is removed. For a row, the window runs from the earlier of row i−23 (the 4-h water input) and t − 26 h (the F1 inputs) to row i+143, the end of its target window (D-43).
  - **Metrics:** MAE, RMSE, R², max |error|, bias, and F1-macro and accuracy on the 5 classes, computed per fold. Seed value = mean of the 5 folds; reported as mean ± std over the 5 seeds. "Mean over sectors" = unweighted.
- **MUST: selection.**
  - ET-level-F1 was chosen from **66 configurations** (16 algorithms × level/Δ target × F0/F1, plus a hybrid). The choice used the **L0** CV (outer seed 42, 10 trials) on the same data.
  - The L1 numbers are therefore a CV estimate after selection on the same rows, not a held-out test.
  - Their selection effect, measured descriptively, is small, but **no independent test set exists** for this target.
- **Compute (PS).** One 4-core laptop, CPU only. ET's 125 L1 nested-CV fits (30 trials each) took 4.85 CPU-h in total, median 143 s per fit (Phase 4 task records).

## 5. Citations (MUST; CC BY 4.0, attribution and indication of changes)

- **Dataset:** Adamo, Tommaso; Colizzi, Lucio; Dimauro, Giovanni; Guerriero, Emanuela; Lomonte, Nunzia (2026), "Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation", Mendeley Data, V2, doi: 10.17632/c837v6p8ph.2. Licence CC BY 4.0.
  - **Checked (P-04, 2026-12-08):** identical to the record page's "Cite this dataset" text, character for character; the page states CC BY 4.0.
- **Source paper of the dataset:** Adamo, T., Colizzi, L., Dimauro, G., Guerriero, E., Lomonte, N. (2026). Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions. *Smart Agricultural Technology* 15, 102558. https://doi.org/10.1016/j.atech.2026.102558.
- **Weather data inside the dataset:** Open-Meteo Historical Weather API (CC BY 4.0), based on ERA5 reanalysis (ECMWF / Copernicus Climate Change Service).
- **Changes (CC BY 4.0 §3(a)(1)(B)).** We used the published preprocessed files unchanged. The 21 F1 features are derived from them; no original file was modified.
- **Site wording.** Describe the site in the record's words: a farm in Arnesano (Lecce, Italy), February–September 2025; sectors open-field tomato ×2, potted tomato, zucchini and blueberry. The source paper calls it a "multi-sector greenhouse"; the paper should not repeat that without checking.
- **Citing the source paper is attribution, not comparison.** Cite it for the dataset and the setting. Do not quote its Table 3 or its model's accuracy (SO).

## 6. Limitations the paper MUST state
1. **The target** is a 144-row window mean of a gappy file, not a forecast at a fixed clock horizon (section 3).
2. **The numbers are CV estimates** after model selection on the same data. There is no held-out test set.
3. **S3** (potted, soilless, 1,118 rows, median window span about 14 days) is not predicted: R² −0.151, bias −4.8 % VWC. The unweighted mean over sectors includes it.
4. **The model needs the planned irrigation volume** over the target window as an input.
5. **One farm, one season (2025), reanalysis weather.** Nothing is shown about other sites or Egyptian open-field conditions.
6. **The 3-day group CV leaks.** Unpurged (L0) scores are optimistic: ET's mean MAE is 1.353 at L0 against 3.138 at L1. Report L1.
7. **No skill over persistence at a fixed 24 h (P-01).** Use this sentence, qualitative and with no numbers, model names or Adamo comparison: *"On a fixed 24-h clock-time target with a chronological split (not reported here), our models did not outperform persistence."* It stops readers taking the window target for a forecast. ET-level-F1 itself was not evaluated on that target, which had different data cleaning and features; do not write that it was.

## 7. Open questions for the member
1. **The Track M result. Resolved (P-01, 2026-12-08):** the qualitative sentence goes in the paper as limitation 7 (§6). Every Track M number stays supervisor-only.
2. **Resolved (P-02):** the neutral sentence is in §3. Original question: should the paper note that the published window counts rows, whereas the source paper defines the target over [t, t + 24 h] (p. 8)? Describing our target exactly (section 3) does not need this sentence.
   - **Recommendation:** one neutral data-description sentence, with no comparison of model accuracy.
3. **Resolved (P-03):** corrected after the tag. Original question: wording in REPORT §11 and REVIEW_PACKET (tag v1.1). These use the R-59 phrase "144 rows ahead". The exact description is "the mean of rows i … i+143".
   - **Recommendation:** use the exact wording in the paper. Correct REPORT §11 in a later commit, if you agree; the tag stays as it is.

---

## Appendix: the paper-safe tables (generated, copied verbatim from `reports/tables/p5_evidence_tables.md`)

### p5_et_L1

PAPER-SAFE (headline). ET-level-F1, purged grouped CV (L1), nested tuning. Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer folds). MAE, RMSE, max |error| and bias in % VWC; bias = mean(predicted − true). F1-macro and accuracy on the 5 agronomic classes.

| sector | MAE | RMSE | R2 | F1_macro | Accuracy | max_abs_err | bias |
|---|---|---|---|---|---|---|---|
| S1 | 1.671 ± 0.188 | 3.654 ± 0.274 | 0.930 ± 0.010 | 0.927 ± 0.015 | 0.936 ± 0.014 | 19.691 ± 1.842 | -0.278 ± 0.177 |
| S2 | 0.700 ± 0.011 | 1.702 ± 0.026 | 0.978 ± 0.001 | 0.846 ± 0.016 | 0.935 ± 0.004 | 12.051 ± 0.449 | 0.146 ± 0.018 |
| S3 | 9.348 ± 0.291 | 11.404 ± 0.422 | -0.151 ± 0.080 | 0.347 ± 0.057 | 0.580 ± 0.026 | 22.740 ± 1.221 | -4.802 ± 1.143 |
| S4 | 1.930 ± 0.028 | 3.140 ± 0.049 | 0.903 ± 0.004 | 0.698 ± 0.011 | 0.822 ± 0.014 | 16.286 ± 0.647 | 0.188 ± 0.007 |
| S5 | 2.041 ± 0.251 | 4.120 ± 0.297 | 0.961 ± 0.010 | 0.928 ± 0.007 | 0.929 ± 0.007 | 37.025 ± 2.021 | 0.394 ± 0.228 |
| mean (unweighted over 5 sectors) | 3.138 ± 0.094 (range over 5 seeds 3.020 to 3.270) | 4.804 ± 0.107 (range over 5 seeds 4.704 to 4.963) | 0.724 ± 0.017 (range over 5 seeds 0.703 to 0.749) | 0.749 ± 0.010 (range over 5 seeds 0.740 to 0.762) | 0.840 ± 0.005 (range over 5 seeds 0.834 to 0.848) | 21.559 ± 0.635 (range over 5 seeds 20.704 to 22.366) | -0.870 ± 0.246 (range over 5 seeds -1.170 to -0.519) |

### p5_persistence_L1

PAPER-SAFE. Persistence (ŷ = moisture at row i, no training) on the same L1 test folds; same aggregation. On the published 144-row window target.

| sector | MAE | RMSE | R2 | F1_macro | Accuracy |
|---|---|---|---|---|---|
| S1 | 3.307 ± 0.000 | 6.143 ± 0.006 | 0.817 ± 0.001 | 0.524 ± 0.001 | 0.780 ± 0.000 |
| S2 | 1.953 ± 0.001 | 4.192 ± 0.001 | 0.896 ± 0.001 | 0.597 ± 0.001 | 0.879 ± 0.001 |
| S3 | 13.250 ± 0.078 | 16.274 ± 0.073 | -1.704 ± 0.095 | 0.282 ± 0.002 | 0.390 ± 0.004 |
| S4 | 3.198 ± 0.008 | 5.099 ± 0.005 | 0.750 ± 0.005 | 0.389 ± 0.001 | 0.679 ± 0.001 |
| S5 | 4.074 ± 0.001 | 6.372 ± 0.009 | 0.933 ± 0.001 | 0.494 ± 0.000 | 0.802 ± 0.000 |
| mean (unweighted over 5 sectors) | 5.156 ± 0.015 (range over 5 seeds 5.146 to 5.183) | 7.616 ± 0.014 (range over 5 seeds 7.606 to 7.640) | 0.338 ± 0.020 (range over 5 seeds 0.319 to 0.362) | 0.457 ± 0.001 (range over 5 seeds 0.457 to 0.458) | 0.706 ± 0.001 (range over 5 seeds 0.705 to 0.706) |

### p5_et_skill_L1

PAPER-SAFE. ET against persistence at L1, on the published 144-row window target, paired on the same folds.

| sector | ET MAE | persistence MAE | ET − persistence (mean over 5 seeds) | range over 5 seeds | ET better in all 5 seeds | skill 1 − MAE/MAE_pers |
|---|---|---|---|---|---|---|
| S1 | 1.671 | 3.307 | -1.636 | -1.933 to -1.426 | yes | 0.495 |
| S2 | 0.7 | 1.953 | -1.253 | -1.262 to -1.234 | yes | 0.642 |
| S3 | 9.348 | 13.25 | -3.902 | -4.391 to -3.544 | yes | 0.295 |
| S4 | 1.93 | 3.198 | -1.268 | -1.305 to -1.231 | yes | 0.396 |
| S5 | 2.041 | 4.074 | -2.034 | -2.304 to -1.745 | yes | 0.499 |

### p5_et_L0_vs_L1

PAPER-SAFE ONLY WITH THE LEAK EXPLANATION, L1 beside it (P-00). L0 = the 3-day group CV, whose test rows sit next to training rows from neighbouring blocks.

| sector | MAE L0 (leaky, do not cite alone) | MAE L1 (purged) | R² L0 (leaky, do not cite alone) | R² L1 (purged) |
|---|---|---|---|---|
| S1 | 0.8 | 1.671 | 0.979 | 0.93 |
| S2 | 0.515 | 0.7 | 0.984 | 0.978 |
| S3 | 2.764 | 9.348 | 0.867 | -0.151 |
| S4 | 1.318 | 1.93 | 0.946 | 0.903 |
| S5 | 1.369 | 2.041 | 0.984 | 0.961 |
| mean (unweighted over 5 sectors) | 1.353 | 3.138 | 0.952 | 0.724 |

### p5_xgb_L1

PAPER-SAFE, OPTIONAL second model. XGB-level-F1 under L1, same aggregation.

| sector | MAE | RMSE | R2 | F1_macro | Accuracy | max_abs_err | bias |
|---|---|---|---|---|---|---|---|
| S1 | 2.132 ± 0.405 | 4.284 ± 0.631 | 0.862 ± 0.057 | 0.883 ± 0.020 | 0.884 ± 0.019 | 17.440 ± 0.967 | -1.146 ± 0.401 |
| S2 | 0.787 ± 0.057 | 1.813 ± 0.158 | 0.976 ± 0.004 | 0.877 ± 0.015 | 0.941 ± 0.010 | 11.539 ± 1.458 | 0.068 ± 0.060 |
| S3 | 9.175 ± 0.204 | 11.570 ± 0.514 | -0.180 ± 0.119 | 0.379 ± 0.031 | 0.587 ± 0.033 | 23.876 ± 1.210 | -4.056 ± 1.597 |
| S4 | 2.230 ± 0.114 | 3.324 ± 0.080 | 0.888 ± 0.013 | 0.646 ± 0.023 | 0.786 ± 0.027 | 15.867 ± 1.383 | -0.512 ± 0.091 |
| S5 | 2.420 ± 0.159 | 4.495 ± 0.195 | 0.955 ± 0.007 | 0.939 ± 0.007 | 0.939 ± 0.007 | 40.890 ± 2.348 | -0.892 ± 0.254 |
| mean (unweighted over 5 sectors) | 3.349 ± 0.101 (range over 5 seeds 3.262 to 3.521) | 5.097 ± 0.238 (range over 5 seeds 4.776 to 5.444) | 0.700 ± 0.034 (range over 5 seeds 0.658 to 0.744) | 0.745 ± 0.009 (range over 5 seeds 0.737 to 0.757) | 0.827 ± 0.010 (range over 5 seeds 0.817 to 0.842) | 21.923 ± 0.807 (range over 5 seeds 21.093 to 22.982) | -1.307 ± 0.395 (range over 5 seeds -1.788 to -0.960) |

### p5_et_hyperparams_L1

PAPER-SAFE. ET search space and the values chosen by the inner CV in the 125 L1 outer-fold fits (5 sectors × 5 seeds × 5 folds). There is no single final hyperparameter set: each outer fold is tuned separately (nested CV).

| hyperparameter | search space | tuned min | tuned median | tuned max | fits |
|---|---|---|---|---|---|
| n_estimators | 100–500, step 50 | 100 | 300 | 500 | 125 |
| max_depth | 3–16 | 3 | 11 | 16 | 125 |
| min_samples_leaf | 1–50 (log scale) | 1 | 4 | 48 | 125 |
| max_features | 0.3–1.0 (fraction of inputs) | 0.3 | 0.535 | 0.999 | 125 |

### p5_dataset

PAPER-SAFE. Published preprocessed files (Mendeley Data V2). The target averages rows i … i+143 of the file; the last three columns (Phase 0 audit) show how far that row window drifts from 24 h of clock time.

| sector | rows | first row | last row | % rows where row i+144 is exactly 24 h later | median span to row i+144 (h) | 90th percentile span (h) |
|---|---|---|---|---|---|---|
| S1 | 9531 | 2025-02-28 15:00:00 | 2025-09-04 18:50:00 | 48.3 | 24.7 | 155.6 |
| S2 | 11929 | 2025-02-28 14:20:00 | 2025-09-23 10:10:00 | 60.1 | 24 | 122.5 |
| S3 | 1118 | 2025-02-14 13:10:00 | 2025-06-25 08:10:00 | 0 | 335.7 | 551.8 |
| S4 | 12676 | 2025-03-01 07:10:00 | 2025-09-23 14:40:00 | 30.1 | 24.3 | 117.3 |
| S5 | 11814 | 2025-02-11 09:20:00 | 2025-09-22 20:00:00 | 19.1 | 28.3 | 115 |

