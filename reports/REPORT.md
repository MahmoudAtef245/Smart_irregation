# Predicting soil moisture 24 h ahead for multi-sector greenhouse irrigation: reproducing and testing Adamo et al. (2026)

*FarmGuard-IS (Smart Irrigation), AquaGuard Egypt. Thesis chapter, ML component.*

**Version.** Every number in this chapter refers to git tag **`v1.0-adamo-comparison`**: the code, configs, saved predictions and tables at that tag reproduce it.

Every number in this chapter comes from `reports/results.csv`, `reports/test_log.csv` or a table generated from them in `reports/tables/` (the source table is named in square brackets). Numbers taken from the paper carry their page and table or figure. Mean absolute error (MAE) and root mean squared error (RMSE) are in % volumetric water content (% VWC).

---

## 1 Purpose

Adamo et al. (2026), *Smart Agricultural Technology* 15, 102558, allocate a limited water supply across five greenhouse sectors with a mixed-integer linear program (MILP). Inside the MILP, each sector has a machine-learning model *f_s* that predicts the soil moisture 24 h after the irrigation decision from the current state and the planned water. The paper's *f_s* is a monotone-constrained XGBoost regressor (p. 10, Sec. 4.4.1). It is embedded in the MILP as linear and binary constraints (p. 6, Sec. 3.1; Appendix A, p. 16).

This chapter asks two questions:

1. **Can the paper's prediction results be reproduced from its published dataset?**
2. **Under a fair, leak-free comparison, can another model predict the same target more accurately?**

The project's rules (CLAUDE.md) and the reviewer's binding decisions R-01 … R-41 (`reports/DECISIONS.md`) fix the protocol. The most important rule: the "better than Adamo" claim must hold against **both** persistence ("moisture in 24 h = moisture now") **and** the best version of the paper's method we could build. Both must be shown on a test set that was used once.

**Answer.**

> Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

- These are in-season test results under the corrected protocol (true 24-h target, chronological split; §4–6).
- The paper's Table 3 is reproduced approximately, under the paper's own protocol (§3).
- The main contribution is the corrected evaluation, not a new model. On the true 24-h target, the paper's method loses to "no change", and no learned model is significantly better than "no change" (§4, §6).
- The models that predict best ignore the water input, so they cannot be used to decide irrigation (§7).

---

## 2 Data

**Source.** The dataset published with the paper: folder `Soil Moisture, Irrigation Actuator and Weather Dat/`, licence CC BY 4.0 (stated in the dataset `README.md` §9; our copy has no `LICENSE.txt`). Attribution and our changes are listed in `data/README.md`. It contains:
- raw sensor and valve logs (`01_raw_data/`);
- the authors' processed files (`02_processed_data/`);
- their scripts (`03_code/`).

It is used read-only. Every derived file is in `data/interim/` and `data/processed/`. The full audit is in `reports/DATA_AUDIT.md`.

**Dataset version.**
- The public record is "Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation", Mendeley Data, **Version 2**, published 14 September 2026, DOI 10.17632/c837v6p8ph.2.
- The paper's data-availability statement (p. 16), and its Sec. 4.1 (pp. 7–8), cite **10.17632/c837v6p8ph** without a version number.
- Our copy's README says **"Version: 1.0"**, with publication date 07/08/2026, the day the paper was received (7 August 2026, p. 1). Its DOI field is still a placeholder.
- Our copy's content matches the Version 2 description: 33,259 rows per sector on the 10-min grid, and 789 events in `final_irrigation_events.csv`.
- **Checked (R-48).** The record lists Version 1 (6 Sept 2026) and Version 2 (14 Sept 2026). Both were downloaded and their SHA-256 checksums verified.
  - Both versions have the same 31 files, with the same file IDs and checksums.
  - Our copy is **byte-identical** to both, for every record file [phase4_dataset_manifest, phase4_dataset_rowdiff].
  - The only difference is an extra notebook in our copy (`inspecting.ipynb`), which is not used.
- **Label mismatch, disclosed.** The README inside the files says "Version: 1.0", while the record is at Version 2. That README is itself unchanged between the record's versions, so the label does not identify the version. Our results were computed on exactly the data the record publishes as Version 2 (and Version 1).
- **Consequence for the reproduction gaps (§3).** Both public versions are identical to our copy, but the published files differ from the data the paper describes:
  - The published S3 file ends on 2025-06-25, while Fig. 4 (p. 9) shows S3 data until late July.
  - The target class mix differs from Fig. 5 (p. 10) by up to 21.7 percentage points (S3 Optimal 55.7 % vs 34.0 %) [class_distribution_vs_paper].
  - The authors' published code does not regenerate the published preprocessed files: re-run unmodified, it gives 6,233 / 8,236 / 0 / 8,764 / 7,320 rows against 9,531 / 11,929 / 1,118 / 12,676 / 11,814 published (DATA_AUDIT §0, finding 3).

  So **the paper's exact training data appears to be unpublished**. The other open causes are the unreported hyperparameters and CV details (seeds, fold assignment, score aggregation).

**Site and crops: the record's wording vs the paper's.**
- *The record* describes one season (February–September 2025) at "a farm in Arnesano (Lecce, Italy)". Its five sectors are open-field tomato ×2, potted tomato, zucchini and blueberry, with weather from ERA5 reanalysis. Our copy's README says "an IoT-instrumented open-field and greenhouse farm".
- *The paper* calls the site a "multi-sector greenhouse" in its title and throughout (e.g. p. 7, Fig. 3).
- So the record calls S1 and S2 open-field tomato, where the paper calls the whole facility a greenhouse. This chapter keeps the paper's term in its title, because it reproduces the paper, but the crop and site descriptions below follow the record.

**Size and dates.**
- The merged layer is a regular 10-min grid from 2025-02-09 00:00 to 2025-09-27 23:00 (33,259 rows per sector) [DATA_AUDIT §2].
- The paper describes "March 2025 to October 2025, … approximately 200 days" (p. 7).
- Five sectors:

| Sector | Record's wording | Paper's wording (p. 7, Table 1; soil type) |
|---|---|---|
| S1 | Open-field tomato | Tomato, sandy clay loam (greenhouse) |
| S2 | Open-field tomato | Tomato, sandy clay loam (greenhouse) |
| S3 | Potted tomato | Tomato, soilless (pot) |
| S4 | Zucchini | Zucchini, sandy clay loam |
| S5 | Blueberry | Blueberry, sandy clay loam |

- The last validated irrigation event per sector:

| Sector | Last validated event |
|---|---|
| S1 | 2025-07-13 |
| S2 | 2025-07-13 |
| S3 | 2025-07-11 |
| S4 | 2025-08-31 |
| S5 | 2025-08-30 |

  After that date a sector only dries down [DATA_AUDIT §3].

**Two data tracks (R-01).**
- **Track R** is the published files exactly as they are, together with the paper's cross-validation. It is used only to reproduce Table 3.
- **Track M** is the corrected data, and every model comparison uses it. It differs from the published files in four ways:
  - the target is the moisture reading exactly 24 h (clock time) after the decision;
  - a fault rule removes sensor artefacts (R-04, D-11);
  - the S5 flow rate is 0.4 L/min;
  - pH and EC error codes are set to missing.

**Track M rows** [phase1_trackM_rowcounts; PHASE1_REPORT §2.1]:

| Sector | Raw readings | After fault rule | Rows with a 24-h target | In-season rows | Dry-down rows |
|---|---|---|---|---|---|
| 1 | 10,743 | 7,953 | 6,666 | 1,260 | 5,406 |
| 2 | 10,475 | 10,346 | 8,729 | 775 | 7,954 |
| 3 | 10,100 | 1,413 | 536 | 535 | 1 |
| 4 | 10,922 | 10,371 | 9,020 | 6,397 | 2,623 |
| 5 | 12,166 | 9,066 | 7,762 | 6,446 | 1,316 |

**Inputs (F0, the paper's inputs, p. 8).**
- Current soil moisture.
- Soil temperatures (0–7 cm and 7–18 cm).
- EC and pH.
- Air temperature, humidity, radiation and rain, lagged by 1 h.
- `water_vol_to_24h`: the litres planned for the next 24 h. This is the decision variable, and the only input allowed to come from after the decision time t (R-09, CLAUDE.md rule 13).

**Split (option C, R-03)** [phase1_split; `data/splits/trackM_split.json`].
- Each sector's irrigation season is cut chronologically 70 / 15 / 15 into train / validation / test, with a 24-h gap at each cut.
- S3 needed 50 / 25 / 25 so that its test set contains at least 3 events; it was not dropped.
- The post-season dry-down is a separate, second test set ("out-of-season").

| Sector | Ratios | Train rows | Validation rows (events) | Test rows (events) | Dry-down test rows |
|---|---|---|---|---|---|
| 1 | 70/15/15 | 845 | 157 (8) | 189 (6) | 5,406 |
| 2 | 70/15/15 | 527 | 108 (43) | 117 (79) | 7,954 |
| 3 | 50/25/25 | 267 | 129 (14) | 134 (4) | 1 |
| 4 | 70/15/15 | 4,339 | 821 (10) | 960 (6) | 2,623 |
| 5 | 70/15/15 | 4,389 | 849 (7) | 967 (7) | 1,316 |

S1, S2 and S3 have small in-season training sets. The S3 dry-down test set has a single row, so its dry-down numbers mean nothing on their own.

---

## 3 Reproduction of Adamo (approximate)

**Model.**
- Adamo's *f_s* is an XGBoost **regressor** with monotone constraints (p. 8, Sec. 4.3; p. 10, Sec. 4.4.1), one model per sector.
- Hyperparameters are not stated in the paper. The assumed values are in ASSUMPTIONS.md.

**Protocol.** Track R (the published target, which is the mean of the next 144 rows), the paper's 3-day stratified group CV (5 folds), and 5 seeds.

**Result** (R-22: mean ± std of the 5 seed-level CV means) [phase1_reproduction]:

| Sector | Metric | Paper (Table 3, p. 11) | Ours | Difference % |
|---|---|---|---|---|
| 1 | MAE | 1.71 | 1.192 ± 0.212 | −30.3 |
| 1 | R² | 0.89 | 0.957 ± 0.018 | +7.6 |
| 2 | MAE | 0.60 | 0.765 ± 0.013 | +27.4 |
| 2 | R² | 0.99 | 0.970 ± 0.001 | −2.0 |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | +41.8 |
| 3 | R² | 0.65 | 0.510 ± 0.091 | −21.6 |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | −14.8 |
| 4 | R² | 0.92 | 0.905 ± 0.003 | −1.6 |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | −5.9 |
| 5 | R² | 0.98 | 0.977 ± 0.003 | −0.3 |

The F1-macro and Accuracy rows are in `tables/phase1_reproduction.md`. Accuracy is within 8 % of the paper in every sector. F1-macro is 3.8–21.1 % below it.

**Agreement.**
- R² is within 8 % of the paper in four sectors; S3 is the exception.
- MAE differs by more than 10 % in four sectors, in both directions. It is lower than the paper's in S1 and S4 and higher in S2 and S3.
- 19 of the 20 paper values lie inside the range of our 25 individual fold scores (`phase1_reproduction.md`, per-fold spread). The one outside is S4 F1-macro.

The reviewer accepted this as an **approximate** reproduction (R-11, R-22). Likely causes of the gaps:
- the paper's exact training data appears to be unpublished. Both public dataset versions equal our copy, but the published files differ from the data the paper describes (§2, R-48);
- the paper does not state the hyperparameters, the seeds, the exact fold assignment or the F1 averaging. The per-sector explanations are in PHASE1_REPORT §3.

---

## 4 Audit of the published setup

**The ladder (R-10)** [phase1_ladder; figure `phase1_ladder_mae.png`]. Adamo's model and persistence are run while the protocol is corrected one step at a time. Pooled-row MAE:

| Level | What changes | Adamo | Persistence |
|---|---|---|---|
| L0 | The paper's setup: published row-window-mean target, shuffled group CV | 1.516 | 3.349 |
| L1 | + purging of CV folds whose target windows overlap training rows | 2.149 | 3.349 |
| L2 | + the true 24-h point target and corrected data (Track M) | 2.666 | **2.223** |
| L3 | + chronological split (option C), scored on validation | 3.863 | **3.030** |

Each step tells us something:
- **L0 → L1.** Part of the L0 score comes from target windows that reach into the training folds. S3 rises from 5.225 to 9.377, because purging removes 77 % of its rows.
- **L1 → L2.** With a point target 24 h ahead, persistence is better than Adamo on MAE in every sector.
- **L2 → L3.** On validation, Adamo beats persistence only in S1 (7.014 vs 7.803).

**R² mostly measures the season/plateau contrast** [phase1_r2_season].
- At L0, Adamo's R² over all rows is 0.575–0.983.
- Inside the irrigation season it is only 0.111–0.575.
- Most of the published R² comes from separating the irrigated season from the flat dry-down. This is why MAE, not R², is the primary metric (D-07, R-08).

**Fairness note (R-26)** [PHASE2_REPORT §12]. Adamo's model has real skill on the paper's own target. At L0, in season, persistence's R² is −3.008 / −0.687 / −1.317 / −0.572 / −1.365 (S1–S5), while Adamo's is 0.111 / 0.501 / 0.575 / 0.480 / 0.548. Adamo loses to persistence only on the true 24-h point target.

That target is the quantity the MILP needs: the moisture 24 h after the decision (R-01). The paper's target is a 24-h row-window mean, and when rows are missing that window can span much more than 24 h. So our finding is about the target definition and the evaluation protocol. It is not a claim that the authors' model is poorly built.

**Other findings of the audit** (DATA_AUDIT, PAPER_SPEC):
- The planned water `water_vol_to_24h` was produced in the historical data by hysteresis control reacting to the moisture inside the target window (pp. 7, 11). Its learned effect is therefore confounded (feedback).
- The published S3 file ends on 2025-06-25, while Fig. 4 (p. 9) shows S3 data until late July.

---

## 5 Methods

**Track M only.** Every comparison and the verdict use Track M (R-01): the true 24-h target, the option-C split, the 24-h gaps, and the dry-down rows excluded from training, tuning and selection (R-15).

**Candidates.** These were all run on the same target, split and metric code.
- Persistence.
- The Adamo reproduction, and XGBoost tuned with the Stage-A budget (R-18).
- Linear, Ridge, Lasso.
- Polynomial ridge (degree 2).
- Decision tree, Random Forest, Extra Trees.
- HistGradientBoosting, XGBoost, LightGBM, each also with monotone constraints on water (R-09).
- SVR (RBF kernel), kNN.
- MLP with ReLU.
- Hybrids ŷ = y(t) + water term + g(other inputs) (R-21, D-18, D-24).

Each algorithm was run with two targets: the level y(t + 24 h), and the change Δ = y(t + 24 h) − y(t), where the model returns y(t) + Δ̂ (R-19). Sequence models (LSTM, GRU) were ruled out (R-16): the in-season training sets are small and gappy (267–4,389 rows).

**Feature sets.**

| Set | Contents |
|---|---|
| F0 | The paper's inputs |
| F1 | F0 + engineered features from past values only (lags, rolling means, rates of change, hours since irrigation, litres in the last 24 h, clock and season) |
| F2 | Only inputs the AquaGuard node can supply: deployable, no pH, EC or 0–7 cm soil temperature |
| F2 + EC | F2 plus EC |
| F0_wt / F1_wt | The planned water split into 0–12 h and 12–24 h windows (Stage C) |

**Variants.** One model per sector (as in the paper), and one pooled model with the sector as a feature. The pooled model's training excludes every sector's validation and test windows ± 24 h (R-12).

**Tuning and selection.**
- *Optuna* (TPE, seed 42) is run inside 3 time-series folds of the training split only, with a 24-h gap (D-15).
- *Staged budget* (R-14, R-17):

| Stage | What is tuned | Trials per configuration and sector |
|---|---|---|
| A (screen) | Every algorithm × {level, Δ} × F0 | 20 |
| B | The top 4 Stage-A configurations on F1, F2, F2+EC and pooled | 50 |
| C (one bounded stage after Checkpoint 2, R-24) | See below | 20 or 50 |

- *Stage C* consisted of:
  - water-timing inputs (C1);
  - hybrid v2, with a measured response curve (C2);
  - an MLP with a standardised target (C3; it fixes bug B-01);
  - XGBoost-Δ on F1 (C4).
- *Selection score* (R-13), computed on validation only. For each sector, skill = 1 − MAE_model / MAE_persistence. The score is the unweighted mean over the five sectors. Ties are broken by the number of sectors with skill > 0, and a model is eligible only if its score is > 0.
- *Water check* (R-20, R-25, D-27): see §7.

**Pre-set rules and the commits that fixed them.** The git history is the evidence that each rule was fixed before the results it governs.

| Rule | What it fixes | First committed in | Relation to the runs |
|---|---|---|---|
| R-01, R-03, R-08, R-11 | Tracks R and M; option-C split; MAE primary; approximate reproduction | `422d91e` (15:20) | Before the single Phase 1 test run (15:23, logged with commit 422d91e) |
| D-11, D-12, A-22 | Fault-rule order; Phase 1 test guard; Phase 1 test model trained on train + validation | D-11/D-12 recorded in `b226b7f`; the code in `422d91e` | The code that ran the test was committed before it. The text was **written before but committed together with** the Phase 1 results |
| R-12 … R-23, D-14 … D-20 | Pooled exclusion; selection rule (R-13); low-data rule; best-Adamo definition (R-18); Phase 2 metric, CV and water flag | `62a2bb9` | **Written before the Phase 2 runs but committed together with their results**. There is no separate earlier commit. The reviewer's Checkpoint 1 message is the external record of R-12 … R-23 |
| R-24 … R-29, D-22 … D-28, A-23 … A-25 | Stage C design, water check, roles, replacement rule (+ 0.01), R-29 verdict form | `b30ffcd` (16:55) | Committed **before** any Stage C run (code `8253f2e`, results `919318e`) |
| R-30 … R-34, D-30 … D-33 | Frozen Phase 3 list, one-run protocol, metrics, bootstrap, Wilcoxon, "better" definition, borderline rule, figures | `c1afa05` (17:29) | Committed **before** the test run |
| D-34 | Bootstrap blocks defined in time (24 h) instead of 144 rows | `657adc2` (17:36) | Committed **before** the test run. Found by the validation rehearsal, not by any test result |
| — | The single Phase 3 test run | `454ef8a` (17:37) | Raw predictions and the test_log rows only; analysis afterwards from the saved file |

**Phase 3 protocol (R-32, D-30, D-31).**
- Every frozen model was retrained once on train + validation with its frozen hyperparameters. The training rows end 24 h before the test period (the A-22 rule).
- Stochastic models (M3, M4) use seeds 42–46. Their per-sample absolute error is the mean over seeds.
- All test predictions were saved to `data/processed/phase3_test_predictions.csv` in that single run, together with permutation importance, SHAP and the Fig. 6 sensitivity.
- Every metric, CI, test and figure was computed afterwards from the saved files.
- A guard in `src/models/phase3.py` refuses a second run (test `tests/test_phase3.py`).
- The Adamo reproduction (R0) was not re-run: its Phase 1 test predictions are reused (R-28). That model was also trained on train + validation (A-22), with paper-default hyperparameters and seed 42. This corrects a remark in R-30; see the note under R-30 in DECISIONS.md.
- **Statistics** (D-31, D-34):
  - *MAE difference* = the unweighted mean over sectors of the per-sector MAE differences.
  - *95 % CI*: moving-block bootstrap with 24-h time blocks, the same draws for both models, 2,000 resamples.
  - *Wilcoxon signed-rank test* on the 5 per-sector MAEs. With 5 sectors, the two-sided Wilcoxon signed-rank test cannot reach p < 0.05 (smallest possible p = 0.0625); it is reported for completeness, and the verdict rests on the block bootstrap.
  - *"Better"* = lower mean MAE **and** a CI entirely below 0.
  - *How many blocks the bootstrap draws on* (D-35, R-36) [phase3_bootstrap_blocks]. Independent 24-h windows = the non-overlapping 24-h windows from the first test row that contain at least one row:

| Sector | In-season test rows | Span (days) | Independent 24-h windows | Blocks per resample, mean (min–max) |
|---|---|---|---|---|
| S1 | 189 | 9.0 | 10 | 8.8 (6–13) |
| S2 | 117 | 32.4 | 22 | 17.8 (12–25) |
| S3 | 134 | 38.0 | 30 | 26.4 (19–35) |
| S4 | 960 | 6.9 | 7 | 7.8 (7–11) |
| S5 | 967 | 8.7 | 9 | 9.6 (9–13) |

  The in-season test covers only 7–30 independent days per sector, 78 in total. The CIs are honest about the time dependence, but they rest on few independent days, especially in S4 and S5. The dry-down set has 45 / 63 / 1 / 20 / 10 windows.

---

## 6 Results

### 6.1 Validation (Phases 2 and 2.5; used for every selection)

Top of the 61-row comparison [phase2_comparison_ABC; figures `phase2_ABC_score_bar.png`, `phase2_ABC_heatmap.png`]:

| Rank | Configuration | Stage | Selection score | Sectors with skill > 0 | Mean validation MAE |
|---|---|---|---|---|---|
| 1 | lasso, Δ, F0, per sector | A | 0.037 | 2 | 5.060 |
| 2 | lasso, Δ, F0_wt, per sector | C | 0.037 | 2 | 5.060 |
| 3 | lasso, Δ, F1, per sector | B | 0.035 | 2 | 5.078 |
| 4 | lasso, Δ, F1_wt, per sector | C | 0.029 | 2 | 5.128 |
| 5 | lasso, Δ, F1, pooled | B | 0.024 | 4 | 5.402 |
| 6 | ridge, Δ, F0, per sector | A | 0.008 | 3 | 5.305 |
| 7 | lasso, Δ, F2, per sector | B | 0.004 | 1 | 5.251 |
| 9 | persistence | A | 0 | 0 | 5.298 |

- Only 8 of the 61 configurations are eligible (score > 0). The best one improves on persistence by 3.7 % on average.
- Every tree ensemble, SVR, kNN and MLP configuration scores ≤ 0.
- The Adamo reproduction scores −0.290; XGBoost tuned on F0 (R-18 (b)) scores −0.270.

**Phase 3 list (frozen, R-30, R-31)** [phase2_phase3_list]:

| Id | Model | Role | Validation score |
|---|---|---|---|
| M1 | lasso-delta-F0 | Overall winner; best MILP-embeddable | 0.037 |
| M2 | lasso-delta-F2 | Best deployable | 0.004 |
| M3 | lgbm-mono-delta-F0 | Best decision-usable; not better than persistence | −0.051 |
| M4 | adamo-type-xgb-timing (monotone XGBoost, level, F0_wt) | Best Adamo: "Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build" | −0.228 |
| M5 | persistence | Naive baseline | 0 |
| M6 | hybrid-v2 | Reported, no role | −0.059 |
| R0 | Adamo reproduction | Reference; Phase 1 test numbers | −0.290 |

### 6.2 Test (one run, phase_tag `phase3`) [phase3_results; phase3_metrics_overall; phase3_metrics_by_sector]

In-season test MAE (the primary metric, unweighted mean over sectors):

| Model | S1 | S2 | S3 | S4 | S5 | Mean (primary) | Pooled-sample MAE | RMSE (mean) | R² (mean) | F1-macro (mean) | Accuracy (mean) | Bias (mean) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 lasso-delta-F0 | 7.054 | 5.690 | 2.776 | 2.881 | 2.159 | 4.112 | 3.052 | 5.954 | 0.251 | 0.508 | 0.743 | +1.574 |
| M2 lasso-delta-F2 | 7.249 | 6.277 | 3.685 | 2.881 | 2.159 | 4.450 | 3.148 | 6.232 | 0.186 | 0.494 | 0.726 | +1.598 |
| M3 lgbm-mono-delta-F0 | 6.568 | 7.325 | 2.994 | 2.559 | 2.245 | 4.338 | 3.011 | 6.102 | 0.199 | 0.519 | 0.741 | +1.809 |
| M4 adamo-type-xgb-timing | 6.800 | 7.753 | 11.618 | 3.155 | 2.403 | 6.346 | 3.845 | 8.036 | −0.135 | 0.411 | 0.602 | −0.100 |
| **M5 persistence** | 8.720 | 3.308 | 2.776 | 2.845 | 2.140 | **3.958** | 3.045 | 5.946 | 0.276 | 0.595 | 0.733 | +0.524 |
| M6 hybrid-v2 | 6.571 | 6.729 | 2.961 | 2.702 | 2.136 | 4.220 | 2.994 | 5.943 | 0.241 | 0.517 | 0.746 | +1.854 |
| R0 Adamo reproduction | 7.761 | 8.414 | 12.925 | 3.005 | 2.372 | 6.895 | 3.955 | 8.804 | −0.345 | 0.459 | 0.610 | −0.643 |

MAPE, maximum absolute error and the per-sector values of every metric are in `tables/phase3_results.md`.

Dry-down test MAE (robustness only, R-15; never part of a verdict):

| Model | S1 | S2 | S3 (1 row) | S4 | S5 | Mean |
|---|---|---|---|---|---|---|
| M1 | 22.606 | 17.458 | 0.934 | 0.801 | 4.295 | 9.219 |
| M2 | 20.683 | 19.345 | 2.202 | 0.801 | 4.295 | 9.465 |
| M3 | 10.371 | 11.707 | 0.120 | 6.140 | 6.101 | 6.888 |
| M4 | 26.936 | 28.094 | 11.493 | 19.512 | 44.288 | 26.065 |
| **M5** | 0.262 | 0.187 | 0.000 | 0.721 | 4.388 | **1.112** |
| M6 | 15.386 | 7.973 | 1.495 | 3.848 | 4.786 | 6.697 |
| R0 | 24.538 | 29.133 | 11.541 | 18.906 | 43.521 | 25.528 |

**Comparison with the paper (indicative only).** The target, split and cleaning differ from the paper's [phase3_vs_paper]. MAE:

| Sector | Paper (Table 3, p. 11) | R0 | M4 | M1 |
|---|---|---|---|---|
| 1 | 1.71 | 7.761 | 6.800 | 7.054 |
| 2 | 0.60 | 8.414 | 7.753 | 5.690 |
| 3 | 3.69 | 12.925 | 11.618 | 2.776 |
| 4 | 2.07 | 3.005 | 3.155 | 2.881 |
| 5 | 2.08 | 2.372 | 2.403 | 2.159 |

The paper's values come from a shuffled CV on its own target. All of our test values are larger in S1, S2 and S4. The gap is a property of the task (§4), not evidence that the reproduction is wrong.

### 6.3 Verdict (R-29) [phase3_comparisons; figure `phase3_comparison_ci.png`]

**(a)** The winner (lasso-delta-F0, M1) is better than the best Adamo model (Adamo-type XGBoost, tuned, with our water-timing input, M4) on the in-season test set:
- MAE difference −2.234 % VWC, block-bootstrap 95 % CI [−2.611, −1.762];
- Wilcoxon signed-rank on the per-sector MAEs: p = 0.188;
- lower MAE in 4 of 5 sectors.

**(b)** The winner is **not distinguishable from persistence** on the in-season test set:
- MAE difference +0.155 % VWC, 95 % CI [−0.230, +0.312];
- Wilcoxon p = 0.625;
- lower MAE in 1 of 5 sectors.

**Verdict.** Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

With 5 sectors, the two-sided Wilcoxon signed-rank test cannot reach p < 0.05 (smallest possible p = 0.0625); it is reported for completeness, and the verdict rests on the block bootstrap.

Other comparisons (difference x − y, 95 % CI):

| Comparison | MAE difference | 95 % CI | Wilcoxon p | Sectors won by x | Result |
|---|---|---|---|---|---|
| Reference: M1 vs R0 (Adamo reproduction) | −2.783 | [−3.231, −2.210] | 0.062 | 5 | better |
| M4 vs R0 (tuning + water timing vs reproduction) | −0.549 | [−0.759, −0.282] | 0.312 | 3 | better |
| M2 vs persistence | +0.493 | [+0.023, +0.629] | 0.438 | 1 | worse |
| M3 vs persistence | +0.381 | [+0.023, +0.566] | 1.000 | 2 | worse |
| M4 vs persistence | +2.388 | [+1.679, +2.772] | 0.312 | 1 | worse |
| M6 vs persistence | +0.262 | [−0.182, +0.459] | 1.000 | 3 | not distinguishable |
| R0 vs persistence | +2.938 | [+2.159, +3.337] | 0.312 | 1 | worse |

On the dry-down test set every model is worse than persistence. M1 is +8.107 [+8.061, +8.224] behind it.

**The figures** are mapped in `reports/FIGURE_MAP.md`:
- `phase3_pred_vs_actual.png`
- `phase3_timeseries.png`
- `phase3_residuals.png`
- `phase3_mae_per_sector.png`
- `phase3_comparison_ci.png`
- `phase3_confusion.png`
- `phase3_class_distribution.png` (paper Fig. 5)
- `phase3_sensitivity.png` (Fig. 6)
- `phase3_shap.png` (Fig. 7)
- `phase3_permutation_importance.png`
- `phase3_learning_curve.png`

**What the winner is.** The saved coefficients are in `models/lasso-delta-F0-v1.0/`.
- In S1 and S2 the lasso keeps a negative weight on current moisture (standardised −6.498 and −4.681). It therefore predicts a pull back towards the sector's typical level (mean reversion).
- In S3, S4 and S5 every weight is zero. The prediction is persistence plus a constant drift: +0.934, +0.080 and −0.093 % VWC.
- The water weight is zero in every sector.

**Learning curve** (validation, D-33) [phase3_learning_curve].

| Fraction of the training split | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 |
|---|---|---|---|---|---|
| M1 mean validation MAE | 5.216 | 5.121 | 5.048 | 5.031 | 5.060 |
| M4 mean validation MAE | 8.613 | 7.487 | 6.766 | 6.556 | 6.973 |
| Persistence | 5.298 | 5.298 | 5.298 | 5.298 | 5.298 |

The linear winner is flat after 40 % of the data. M4 improves with more data but stays far above persistence. More data of the same kind is unlikely to change the ranking.

### 6.4 Sensitivity analysis: pooled-row weighting (R-38, D-36) [phase3_comparisons, pooled columns]

**This is a sensitivity analysis, not the verdict.** The primary metric weights each sector equally (R-13, D-31). That choice was fixed before any run and is unchanged.

Here every test row counts equally instead, so S4 and S5 carry 1,927 of the 2,367 in-season rows. The CIs come from the same block-bootstrap draws as the primary comparison (2,000 resamples).

| Comparison (in-season test) | Pooled-row MAE difference | 95 % CI | Result | Primary result (§6.3) |
|---|---|---|---|---|
| M1 − M4 (winner vs best Adamo) | −0.793 | [−1.066, −0.488] | better | better |
| M1 − M5 (winner vs persistence) | +0.007 | [−0.128, +0.068] | not distinguishable | not distinguishable |
| M1 − R0 (reference) | −0.903 | [−1.332, −0.527] | better | better |
| M2 − M5 | +0.103 | [−0.059, +0.156] | not distinguishable | worse |
| M3 − M5 | −0.034 | [−0.248, +0.123] | not distinguishable | worse |
| M4 − M5 | +0.801 | [+0.425, +1.062] | worse | worse |
| M6 − M5 | −0.051 | [−0.233, +0.073] | not distinguishable | not distinguishable |
| R0 − M5 | +0.910 | [+0.478, +1.320] | worse | worse |
| M4 − R0 | −0.109 | [−0.305, +0.015] | not distinguishable | better |

**The verdict does not change**, because equal sector weighting was fixed before the runs. Under pooled-row weighting the outcome is also the same: the winner is better than the best Adamo model and not distinguishable from persistence.

Three secondary results change:
- M2 and M3 move from "worse than persistence" to "not distinguishable".
- M4's gain over the reproduction is no longer significant.

On the dry-down set every model stays worse than persistence under both weightings.

### 6.5 Proposal KPI (R-40, D-38) [phase3_kpi]

The KPI is the FarmGuard-IS Stage 1 proposal target: **RMSE < 3 % VWC**. "Met" means the unweighted mean of the sector RMSEs is below 3; the pooled-row RMSE is shown beside it.

| Model | Data type | Test set | Mean sector RMSE | Pooled-row RMSE | Sectors under 3 | KPI |
|---|---|---|---|---|---|---|
| M1 winner (lasso-delta-F0) | real, public greenhouse dataset | in-season | 5.954 | 5.137 | none | **not met** |
| M5 persistence | real, public greenhouse dataset | in-season | 5.946 | 5.366 | none | **not met** |
| M1 winner | real, public greenhouse dataset | dry-down | 9.652 | 17.433 | S3, S4 | not met |
| M5 persistence | real, public greenhouse dataset | dry-down | 1.748 | 1.867 | S1, S2, S3, S4 | met |

In season, neither the winner nor persistence meets the KPI, in any sector. Persistence does meet it on the flat dry-down, where moisture hardly changes. So, on this data, at a 24-h horizon:
- the KPI says more about the period evaluated than about the model;
- a model can only be credited with meeting it if it also beats persistence on the same rows.

The KPI rows for every model are in `tables/phase3_kpi.csv`.

---

## 7 Water response

The MILP uses *f_s* to ask: "if I give this sector W litres, where will its moisture be in 24 h?" A model is only useful for that if it responds to W in the measured direction and by roughly the measured amount.

**Measured event response** (R-20, D-16) [phase2_water_effect; figure `phase2_event_response_explore.png`].
- The immediate rise after an irrigation episode, per litre, on train + validation (median, 95 % CI):

| Sector | Median rise per litre | 95 % CI |
|---|---|---|
| S1 | 0.080 | [0.029, 0.276] |
| S2 | 0.058 | [−0.012, 0.342] |
| S3 | 0.224 | [0.119, 0.530] |
| S4 | 0.070 | [0.023, 0.160] |
| S5 | −0.008 | [−0.205, 0.113] |

- The effect is clearly positive in S1, S3 and S4.
- In S2 the CI includes zero.
- S5 (blueberry) shows no detectable effect.

**Response by lag: the 0–12 h vs 12–24 h finding** (D-23) [phase2_water_lags, phase2_response_fit; figure `phase2_response_curve.png`].
- The rise measured 0–12 h after the end of an episode is significantly positive in S1–S4 (train + validation).
- The rise measured 12–24 h after it is not significant in any sector.
- Fitting r(x) = r0 · exp(−x / T) to the hourly response gives decay times:

| Sector | T (hours) | Source |
|---|---|---|
| S1 | 0.83 | own fit |
| S3 | 3.72 | own fit |
| S4 | 6.37 | own fit |
| S2, S5 | 2.46 | pooled fit (no detectable own effect) |

- **What this means.** Water given in the first half of the 24-h window has drained by the time the target is read. Only water given in the last 12 h can be seen in the moisture at t + 24 h.
- So the paper's single input "litres in the next 24 h" mixes water that matters with water that does not. For the MILP it would be better to model the decision by time window, or to move the target closer to the irrigation.

**Accuracy vs usability** (R-25, D-27, D-32) [phase3_water_status; figure `phase3_sensitivity.png`].
- *How the check works.* A model passes in a sector if its partial-dependence slope on the water input is positive and its predicted rise over a median episode reaches the threshold set by the measured effect. Sector/input pairs with no significant measured effect are "cannot be checked".
- The per-model status (validation-period fits, as on the model cards):

| Model | Pass | Fail | Borderline | Cannot be checked |
|---|---|---|---|---|
| M1 lasso-delta-F0 | — | S1, S3, S4 | — | S2, S5 |
| M2 lasso-delta-F2 | — | S1, S3, S4 | — | S2, S5 |
| M3 lgbm-mono-delta-F0 | S1, S3, S4 | — | — | S2, S5 |
| M4 adamo-type-xgb-timing (12–24 h input) | S2, S3, S4 | S1 | — | S5; the 0–12 h input everywhere |
| M5 persistence | — | S1, S3, S4 | — | S2, S5 |
| M6 hybrid-v2 (12–24 h input) | S1, S2, S3, S4 | — | — | S5; the 0–12 h input everywhere |
| R0 Adamo reproduction | S4 | S3 | S1 (rise 0.495 vs threshold 0.5: "borderline (fail)") | S2, S5 |

- **The most accurate models (M1, M2) do not respond to water at all.** They predict well because "no change, plus a little drift" is close to the truth most of the time.
- The models that respond correctly to water (M3, M6) are less accurate than persistence:
  - M3: +0.381 [+0.023, +0.566], worse;
  - M6: +0.262 [−0.182, +0.459], not distinguishable.
- *Sensitivity (paper Fig. 6 equivalent).* Median predicted gain for 60 extra minutes of irrigation:
  - M3: 0.51 / 0 / 4.81 / 1.51 / 0.05 % VWC (S1–S5).
  - M6, pulse placed in the last hour: 6.15 / 2.27 / 7.32 / 3.00 / 8.07. The S5 value is not plausible, because no water effect is detectable in S5. It comes from hybrid v2's tuned scale applied to the pooled response shape.
  - M6, pulse in the first hour: near zero, as the measured lag response says.
- **Water check after the Phase 3 refit** (R-39, D-37) [phase3_water_check_refit, phase3_m6_s5_cause].
  - The check was repeated on every saved Phase 3 model (trained on train + validation), with the PDP averaged over its own training rows. No test row is read.
  - Every pass and fail is unchanged except one: **M2 in S3 moves from fail to pass**, because the refit gave it a positive water weight there (rise 0.751 over the median episode).
  - M2 still fails in S1 (rise 0.160 < 0.5) and S4, so it is still not decision-usable.
  - Each model card shows both results.
- **Plausibility flag** (R-39). In sectors with no detectable event effect, a response larger than the largest 95 % CI upper bound measured in any sector is "implausible". The bounds are 0.530 per L for the immediate effect, 0.199 for lag 0–12 h and 0.198 for lag 12–24 h; all three come from S3.
  - **No pair is flagged.**
  - M6 in S5 responds 0.083 % VWC per L with water spread over the 12–24 h window, and 0.336 per L for a last-hour pulse. Both are below those bounds.
  - **Relative to S5's own bound** (R-39 note) [phase3_water_check_refit, `ratio_pulse_to_own_bound`]: the pulse response is **2.97 ×** S5's own 95 % CI upper bound for the immediate effect (0.336 vs 0.113 per L). The window ratio is undefined, because S5's own bound at lag 0–12 h is negative: its measured effect, [−0.469, −0.039], is significantly *negative*.
  - **Weakness of the rule.** The cross-sector maximum is set by S3, a potted, soilless sector with a different growing medium. The limit is therefore too loose for the soil sectors. The literal result, "within measured range", is kept and was not relabelled after the outcome was seen.
  - **Cause: unexplained.** On S5's training rows, the 24-h change is +0.167 % VWC on average when water is planned in the last 12 h and −0.242 when it is not. However, the least-squares slope of the 24-h change on M6's effective-water term is only 0.018 per weighted litre, against M6's a = 0.412. The training rows therefore do not explain the size of a.
  - A possible reason, *not tested*: a was tuned jointly with g on small S5 water volumes (median episode 6.4 L), where the inner-CV accuracy hardly depends on a.
- **No model in this study is both more accurate than persistence and physically usable for deciding water.** M3 is the best compromise found: it passes in every checkable sector and is 0.381 % VWC worse than persistence on the in-season test.

---

## 8 Error analysis

Source: [phase3_error_analysis; figures `phase3_timeseries.png`, `phase3_residuals.png`, `phase3_confusion.png`].

- **Season end is where every model fails.** The in-season test windows end at each sector's last irrigation + 24 h, when irrigation stops and the soil starts to dry. MAE over the last 3 days vs before:

| | S2 | S4 | S5 |
|---|---|---|---|
| M1, last 3 days | 17.25 (5 rows) | 4.30 | 3.87 |
| M1, before | 5.17 | 1.78 | 1.42 |
| Persistence, last 3 days | 3.00 | 4.25 | 3.88 |
| Persistence, before | 3.32 | 1.76 | 1.39 |

- **The same effect shows when no water is planned.** In S4 and S5, rows with no water planned for the next 24 h have MAE 6.63 and 5.29 for M1, against 2.21 and 1.58 for rows with water. No model learned that "no water ahead" means drying.
- **S2: mean reversion to the wrong level.**
  - M1 has a bias of +5.556 in S2; persistence has +0.812.
  - S2's moisture fell through the season [phase3_level_by_split]: the mean current moisture is 49.45 % VWC in training, 45.09 in validation and 39.51 in test. The lasso's pull towards the training level makes it over-predict.
  - This is the main reason M1 loses S2 to persistence (5.690 vs 3.308).
- **S1: mean reversion helps.** S1 moisture swings strongly after each irrigation and falls back quickly (T = 0.83 h). Every learned model beats persistence there (M1 7.054, M3 6.568, persistence 8.720).
- **S3: level models break down.** M4 and R0 have biases of −10.84 and −11.75 in S3: they predict far too dry for the soilless pot in its test period.
  - The pot's level jumps between periods [phase3_level_by_split]: mean moisture is 84.72 % VWC in training, 59.29 in validation and 87.92 in test.
  - A level model trained on train + validation learns the drier validation level.
  - Δ models only predict the change, so they are unaffected: M1 equals persistence, with MAE 2.776 in both.
- **Errors are largest in the dry classes.** For M1 in S2, MAE is 20.81 when the true class is "Danger" against 2.82 when it is "Optimal". For M1 in S1, it is 14.34 for "Stress" against 5.04 for "Optimal".
  - The F1-macro values (in-season means 0.411–0.595) are far below the paper's 0.66–0.98 (Table 3, p. 11).
  - The confusion matrices (`phase3_confusion.png`) show predictions shifted from the dry classes towards "Optimal". The rare "Danger" class (a handful of test rows) is never predicted by the learned models.
- **Ranking depends on how sectors are weighted.**
  - On the pooled-sample MAE, which is dominated by S4 and S5 (1,927 of 2,367 rows), M6 (2.994) and M3 (3.011) are ahead of persistence (3.045) and M1 (3.052).
  - With confidence intervals (§6.4) none of these differences is distinguishable from zero. The learned models help most where data is plentiful, but not significantly.
- **Dry-down.** Persistence is almost exact on the flat tail (mean MAE 1.112). The learned models predict a recovery towards in-season levels that never comes:
  - M1: S1 22.61, S2 17.46;
  - M4: S5 44.29.
- **What the models rely on.**
  - Permutation importance is dominated by current moisture in every model (M1: 3.608).
  - SHAP for M3 ranks soil moisture (1.703) above `water_vol_to_24h` (0.393).
  - SHAP for M4 ranks soil moisture (3.271) above radiation (0.72) and `water_vol_12_24h` (0.461).

---

## 9 Limitations

- **One greenhouse, one season, small in-season samples.** S1–S3 have 267–845 training rows, and S3 is a soilless pot with 4 test events. The per-sector tests use 117–967 rows.
- **Five sectors limit the Wilcoxon test.** Its smallest attainable p is 0.0625. Significance claims rest on the block bootstrap, whose 24-h blocks assume the dependence dies out within a day.
- **The water effect is confounded.** The historical irrigation was triggered by moisture (hysteresis control), so "more water" and "drier soil" occur together. A model fitted to these data cannot fully separate the causal effect of water. Our water check uses event-based estimates to reduce, not remove, this problem.
- **Hyperparameters of the paper's model are not stated in the paper**, so R0 uses assumed values (ASSUMPTIONS.md). M4 is our own tuned version. A stronger Adamo-type model may exist.
- **The MILP was not re-run.** This chapter concerns the prediction model only; decision-level results (water use, sectors in range, solver time) are the paper's (Figs. 8–11).
- **Greenhouse vs open field.** The data are from a greenhouse with drip irrigation. AquaGuard targets open fields in Egypt, with higher evaporation, sandier soils and rain only rarely. Transfer is untested.
- **Sensor resolution.** Moisture readings are integers (1 % VWC). This sets a floor under the MAE and makes small water effects hard to see (the 0.5 % VWC threshold in D-17).
- **Some deviations from the paper were necessary.**
  - The fault rule, the true 24-h target, the S5 flow rate and the S3 split ratio are recorded in ASSUMPTIONS.md and DECISIONS.md.
  - The paper's own setup is reported as Track R and was not used for the verdict.

---

## 10 Implications for AquaGuard and next steps

1. **Use persistence plus a measured water-response term as the baseline controller model.**
   - Persistence, or persistence plus a small drift (which is what M1 is in S3–S5), is as accurate as anything we trained.
   - Hybrid v2 (M6) adds a water term of the form a·(water weighted by the measured response curve). On the test set it is not distinguishable from persistence, and it passes the water check in every checkable sector.
   - A model of this form is transparent and trivially MILP-embeddable, and its water response can be checked against field events.
   - It still needs a per-sector scale fitted to measured events rather than tuned for accuracy (see the implausible S5 response in §7).
2. **Change the decision model, not just the regressor.** Water given early in the window (0–12 h after the decision, i.e. more than 12 h before the target reading) has no detectable effect at t + 24 h (§7). The irrigation decision should be planned in shorter windows (for example 6 h), each with its own response, or with a shorter target horizon. This matches how drip pulses actually act.
3. **Collect data that separates cause from effect.** On the AquaGuard field node, schedule a small number of planned irrigation pulses that do not depend on the current moisture (randomised timing and volume, within agronomic limits). Even a few weeks of such data would give an unconfounded water-response estimate per sector.
4. **Deployable inputs are enough.** The best deployable model (M2, node inputs only) is close to M1 (4.450 vs 4.112 on test). pH and EC add little, which favours a cheap node.
   - **Caveat: the weather inputs in this dataset are ERA5 reanalysis** (via the Open-Meteo archive, interpolated to the site coordinates), **not on-site sensors** (dataset README §3; the record's description).
   - "Deployable" here means the node could supply the same *kind* of input. A node's own air-temperature, humidity, rain and radiation sensors would measure the field microclimate, which can differ from reanalysis. A forecast feed would add its own errors.
   - Models trained on ERA5 inputs must therefore be re-checked on node-measured weather before deployment.
5. **Detect the dry-down.** All learned models fail when irrigation stops. A rule-based "no irrigation planned → use persistence or a drying curve" switch, or an explicit drying-rate feature, should be added before deployment.
6. **Revisit sequence models only with live data.** LSTM, GRU and 1D-CNN models were ruled out here (R-16) because the in-season series are short and gappy. They become reasonable once AquaGuard has months of continuous, gap-free logs per field.
7. **Re-validate on Egyptian field data before any claim of transfer.** The pipeline (`src/`, `configs/`) can be re-run on new data with one command per phase (README.md).

---

## 11 Phase 4: candidates under the paper's own protocol (Track R), in progress

*This section is added after tag `v1.0-adamo-comparison`. The Phase 4 numbers will cite tag `v1.1-trackR`. Results are added at Checkpoint 4 (R-42 … R-50).*

**Protocol.** The protocol is that of the reproduction in §3: published files, the row-window target, 5-fold StratifiedGroupKFold with 3-day groups, 5 seeds, per-sector models and the four paper metrics. Hyperparameters are tuned by nested CV inside each outer training fold (R-43). The data are byte-identical to the public record (R-48).

**Time budgets and machine load (R-50).**
- *Screening* (66 configurations, seed 42, 10 trials) had a time cap per outer fold. On this 4-core laptop, running 7 jobs at once, slow models hit it: 190 tasks stopped before their 10 trials, among them every RF task. So **the screening ranks of capped configurations depend on machine load**: a faster or less loaded machine completes more trials and may rank them differently.
- Two capped configurations ranked near the top (better than, or within 10 % of, 5th place): ExtraTrees and RF, both level, F1. They were re-screened with their full 10 trials, 4 workers and a cap that does not bind, before the top 5 were chosen.
- Every other capped configuration is labelled "under-tuned in screening", with its trial counts (`reports/tables/phase4_screen.md`).
- *The finals do not depend on machine load.* Their budget is the trial count (30), with fixed seeds. The only time limit is a per-trial safety net; a task that reaches it is logged and re-run without it. With one thread per model, results are bit-identical across worker counts (checked on three tasks, `phase4_identity_test.csv`).
