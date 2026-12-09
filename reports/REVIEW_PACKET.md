# REVIEW PACKET

## One-page summary (final, tag `v1.0-adamo-comparison`)

**Project.** FarmGuard-IS (AquaGuard Egypt), ML component. The task was to reproduce, and then try to beat under a fair comparison, the 24-h soil-moisture model of Adamo et al. (2026), *Smart Agricultural Technology* 15, 102558, on the paper's own public greenhouse dataset (5 sectors, 2025).

**Verdict (R-37).** Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

**What the work contributes.**
1. **An approximate reproduction of Table 3** under the paper's protocol. R² is within 8 % in 4 of 5 sectors. 19 of the 20 paper values fall within our range of fold scores.
2. **A corrected evaluation** (Track M): the true 24-h target, fault-cleaned data and a chronological split with 24-h gaps. The ladder shows why the published accuracy does not carry over: pooled MAE for Adamo vs persistence goes from 1.516 vs 3.349 (L0) to 3.863 vs 3.030 (L3, validation).
3. **A fair, staged comparison** of 61 configurations, selected on validation only, followed by one guarded test run.
4. **A measured water-response finding.** Water planned for the first 12 h of the 24-h window has no detectable effect on moisture at t + 24 h. Only the last 12 h matter, with decay times of 0.8–6.4 h.

**Key numbers** (in-season test, MAE in % VWC, unweighted mean over the 5 sectors):

| Model | MAE | − persistence, 95 % CI |
|---|---|---|
| M1 lasso-Δ F0 (winner, best MILP-embeddable) | 4.112 | +0.155 [−0.230, +0.312], not distinguishable |
| M2 lasso-Δ F2 (best deployable) | 4.450 | +0.493 [+0.023, +0.629], worse |
| M3 LightGBM-mono-Δ (best decision-usable) | 4.338 | +0.381 [+0.023, +0.566], worse |
| M4 Adamo-type XGBoost, tuned, with water timing (best Adamo) | 6.346 | +2.388 [+1.679, +2.772], worse |
| M5 persistence | 3.958 | — |
| M6 hybrid v2 (reported, no role) | 4.220 | +0.262 [−0.182, +0.459], not distinguishable |
| R0 Adamo reproduction (Phase 1 test) | 6.895 | +2.938 [+2.159, +3.337], worse |

- Wilcoxon: with 5 sectors the smallest possible p is 0.0625, so the verdict rests on the 24-h block bootstrap. That bootstrap draws on 78 independent test days in total, 7–30 per sector.
- Pooled-row weighting (sensitivity analysis): same verdict. Winner − best Adamo = −0.793 [−1.066, −0.488]; winner − persistence = +0.007 [−0.128, +0.068].
- Dry-down test: persistence beats every model.

**What can and cannot be claimed.**
- *Can:* the paper's method loses to "no change" on the true 24-h target, and our winner beats the paper's method by a clear margin. That margin comes from persistence, which the winner essentially is.
- *Cannot:* that any model beats persistence, or that any accurate model can decide irrigation. The accurate models (M1, M2) ignore water. The water-usable ones (M3, M6) are not more accurate than persistence.
- *KPI* (proposal: RMSE < 3 % VWC; real, public greenhouse dataset): **not met** by the winner (5.954) or by persistence (5.946) in season. Persistence meets it only on the flat dry-down (1.748).

**Integrity.**
- Rules were committed before the runs they govern: Stage C in `b30ffcd`; Phase 3 in `c1afa05` and `657adc2`. The single test run is `454ef8a`.
- `test_log.csv` holds 152 rows (12 `phase1_adamo` and 140 `phase3`); no test evaluation was added at Checkpoint 3 or after it.
- Every number reproduces from tag `v1.0-adamo-comparison` with `python -m src.run_phase3` (README).

**Housekeeping.**
- The paper PDF was never tracked. The dataset is CC BY 4.0, and attribution is in `data/README.md`; its authors and DOI are still placeholders in our copy.
- **Nothing has been pushed** (waiting for "push approved").
- No new modelling phase without approval.

---

## Checkpoint 6: P-09 supervisor documents (2026-12-09)

**P-09 replaces P-00.** There are two documents for the supervisor:
- (A) a comparison under the paper's own protocol;
- (B) a methods-and-results document for ET-level-F1 alone, with no comparison with Adamo and no claim of improvement.

The like-for-like setting is **L0**. **No new training or tuning.** No row was added to `results.csv` or `test_log.csv`. Nothing pushed.

### What I did
- **Recorded P-09 before acting** (commit `9cec4f9`):
  - P-05 … P-08 marked "deferred by P-09; may be run later";
  - BUG_LOG B-02 relabelled "Open, deferred; does not affect L0";
  - D-51: refit rules fixed before any refit;
  - A-26 … A-28: flow rate, sensitivity rows and SHAP aggregation.
- **`src/evaluation/p09_reports.py`** (config `configs/p09_reports.yaml`).
  - Tables come from the recorded L0 task records (tag `v1.1-trackR`). The script **asserts** that every reproduction and ET string, and every "k/5 seeds" count, equals the committed `phase4_trackR.csv`.
  - Figures go to `reports/{paper,supervisor}/figures/` (PNG 300 dpi + PDF).
  - Table blocks in the two documents are filled from the generated CSVs.
- **Refits** (labelled on every figure and table):
  - **Fig. 6 analogue:** the 5 seed-42 fold models per sector and model, out of fold. **All 50 refits reproduce the recorded fold predictions exactly** (max \|Δ\| = 0; `p9_refit_identity.csv`).
  - **Fig. 7 analogue and ET importance:** one refit per sector on all rows. ET uses the recorded set of seed 42, fold 0; the reproduction uses A-05. TreeSHAP on 500 rows per sector. Additivity error: ≤ 8.5e-13 (ET) and ≤ 6.9e-05 (XGBoost, float32).
- **Supporting edits:**
  - `reports/SUPERVISOR_COMPARISON.md` points to the new document.
  - REPORT §11.6 and PAPER_EVIDENCE: L1 numbers labelled "superseded" (see the deviations below).
  - README: phase 6 command.

### Commands
```powershell
.\.venv\Scripts\python.exe -m src.evaluation.p09_reports --config configs/p09_reports.yaml --stage all
```
- `--stage tables`, `figures` and `docs` each take seconds and re-run no model.
- `--stage refit` re-runs the labelled refits. It took **about 23 min** on this laptop, under the 30-min warning line (rule 9): sensitivity about 5 min, SHAP about 18 min (file timestamps 07:53 → 08:15).

### Key results (from `reports/tables/p9_*`)
- **ET vs Table 3 (indicative).** ET's 5-seed mean beats the published value in **14 of 20** cells: MAE 5/5, accuracy 4/5, R² 4/5, **F1-macro 1/5**. One win (S5 R²) is equal at the paper's 2-decimal precision.
  - Not beaten: F1-macro in S1, S2, S4 and S5; accuracy in S2; R² in S2.
- **ET vs our reproduction** (paired, all 5 seeds): better in 18 of the 20 Table 3 cells and in 23 of 25 with RMSE. Not in S2 F1-macro (2/5 seeds) or S5 R² (4/5 seeds).
- **ET, L0** (unweighted over sectors, mean ± std over 5 seeds): MAE 1.353 ± 0.082 % VWC, R² 0.952 ± 0.006.

### Files and figures
- **A:**
  - `reports/supervisor/COMPARISON.md`;
  - figures `A_table3_side_by_side`, `A_fig5_side_by_side`, `A_fig6_side_by_side`, `A_fig7_side_by_side`.
- **B:**
  - `reports/paper/METHODS_AND_RESULTS.md` and `reports/paper/FIGURE_MAP.md`;
  - figures `fig4_dataset_soil_moisture`, `fig5_class_distribution`, `fig6_sensitivity`, `fig7_shap_global`, `figS1_et_shap_summary`, `figS2_et_feature_importance`, `figS3_et_pred_vs_target`, `figS4_et_metrics_per_sector`.
- **Tables:** `p9_comparison.{csv,md}`, `p9_summary.csv`, `p9_et_l0.{csv,md}`, `p9_et_hyperparams_l0.csv`, `p9_class_shares.csv`, `p9_sensitivity_boxstats.csv`, `p9_refit_identity.csv`, `p9_shap_global.csv`, `p9_shap_by_sector.csv`, `p9_et_mdi.csv`, `p9_shap_additivity.csv`.
- **Data:** `data/processed/p9_shap_{et,repro}.csv`.
- **Not reproduced:** Figs. 8–11, because they need the optimisation model. Figs. 1–3 are illustrations and photos.

### P-05 … P-08: what exists for a later re-run
- **Committed** (commit `055bb89`): the B-02 purge check (`src/evaluation/purge_check.py`, `reports/tables/p5_purge_check{.csv,.md,_by_sector.csv}`). It measures the overlap of training and test windows in all 125 L1 outer folds.
- **Not started:**
  - the strict-purge rule and its unit test;
  - fold sizes under it;
  - a low-data rule;
  - a runtime estimate;
  - the Track M overlap check.
- **The text of P-05 … P-08 was never recorded in this repository**, so DECISIONS lists them by their place in P-09 only. Please send the text if it should be filed.

### Deviations and new assumptions
- A-26: 1.1 L/min in every sector for the Fig. 6 scenarios (the published volumes).
- A-27: sensitivity rows = all rows, out of fold.
- A-28: SHAP aggregation = unweighted mean over sectors.
- **"Superseded" label on L1.** P-09 says the old L1 numbers "keep their 'superseded' label", but no such label existed: they were marked "on hold" in PAPER_EVIDENCE only. I added "superseded (B-02)" to REPORT §11.6, PAPER_EVIDENCE and the old SUPERVISOR_COMPARISON header. The numbers themselves are unchanged.
- **"Dataset identical to the version the paper used".** What we can verify is that our files are byte-identical to the record version the paper cites (V1, the only version then; D-45, P-04). COMPARISON §3 note 1 also lists the three facts suggesting the paper's training data differed from these files (S3 end date vs Fig. 4, class mix vs Fig. 5, the authors' code). I did not drop that caveat.

### What looks suspicious
1. **ET's SHAP is led by calendar features**: doy_sin, quarter, doy_cos (Fig. 7 analogue). Under random 3-day blocks, these let the model interpolate between neighbouring training dates. This is a likely mechanism for part of the L0 optimism. It is stated in both documents.
2. **ET's water response is non-monotone.** 38–54 % of rows in S3 and 42–54 % in S4 have a negative predicted gain, with a median of about 0. ET as fitted is not decision-usable there. This is stated in both documents.
3. **Plateaus in the out-of-fold predictions** (S1, S2, S5) sit at rows just before file gaps or the season end, where the 144-row window jumps into a drier period.

### Open questions for the reviewer
1. Document B shows **persistence as a reference row**, phrased as "not a claim about the model", with no wording about beating it. Keep it or remove it?
2. Document B includes the P-01 qualitative sentence about the fixed 24-h target (limitation 4). Keep it under P-09?
3. Should P-05 … P-08 be filed with their full text now (see above)?

### Plan
Stop here. Nothing further until "continue".

---

## Phase 4 closed: R-58 … R-60 applied, tag `v1.1-trackR` (2026-12-08)

Checkpoint 4c passed. Wording only. No model was trained, tuned or re-run, and the test log is unchanged.

| ID | Applied as |
|---|---|
| R-58 | The post hoc table is labelled **"screen ran seed 42 only"** in `phase4_trackR.md` and REPORT §11.4. The seed 43–46 check is named as the selection-effect evidence. §11.4 states the finding plainly: the advantage over the reproduction comes from the **F1 past-data features** (14 of the 15 candidates that win in all 5 sectors use F1), not from tree ensembles in general (the median screened candidate is worse than the reproduction, +0.187 % VWC). In `phase4_trackR.md` the counts are computed from the summary table |
| R-59 | Every statement that a model beats persistence on Track R now says "on the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h)". This covers REPORT §11.5, §11.6 (caption and bullet), §11.7 and §11.8 sentence 2, the `phase4_trackR.md` persistence caption, and the Checkpoint 4c section below. §11.6 adds the Track M contrast: no model beat persistence on the true 24-h target (winner +0.16 % VWC, 95 % CI [−0.23, +0.31], R-37). The verdict in REPORT §11.8 and in the Checkpoint 4c section below match number for number (checked by script) |
| R-60 | Committed and tagged `v1.1-trackR` locally, on the commit that adds this section. **Nothing pushed.** Phase 4 is closed; no new modelling phase without approval (R-41) |

- **"The mean of rows i to i+143"** (P-03; at tag v1.1-trackR this read "144 rows ahead"). This is `horizon_rows_trackR: 144` in `configs/phase1.yaml`: the published target averages rows i to i+143 of the file, row i included, 24 h only if the 10-min rows are gap-free. See PHASE1_REPORT §5 for the 144 rows and REPORT §4 for the window spanning far more than 24 h.
- **Track M numbers.** They keep citing `v1.0-adamo-comparison`; the Track R numbers cite `v1.1-trackR`.

---

## Checkpoint 4c: R-52 … R-57 applied (reporting only), REPORT §11 written (2026-12-08)

Checkpoint 4b passed. No model was trained, tuned or re-run; no Phase 3 file or test_log row was read or written (the 4b audit still passes: `phase4_4b_audit.csv`). **Not tagged, not pushed.**

### Commits since Checkpoint 4a (all local)

| Commit | Content |
|---|---|
| `5ca05a4` | R-51 chain raw results (L0/L1 task files, prediction files, logs), results.csv +250 rows |
| `2620cb8` | Audit script `src/evaluation/phase4_audit.py` and its tables |
| `014ad54` | Checkpoint 4b tables and the three display fixes (ASCII console echo, `\|` in markdown headers, run summary keyed on level) |
| `6c19fd5` | R-52 … R-57 recorded in DECISIONS before being applied; screening raw files (`screen`, `rescreen`, `identity`) committed (R-54) |
| `526ea05` | **R-52 … R-57 applied**: persistence floor, post hoc screen table, aggregation captions, pooled reconciliation, verdict, REPORT §11, D-50 |
| this commit | REVIEW_PACKET Checkpoint 4c |

- **About `526ea05`.** An earlier attempt at this step made it, but its report never reached you, and it did not update this packet.
- **How I checked it.** I re-ran `--stage tables`, and every committed table regenerated byte-identically. The figure PDF differed only in its embedded timestamp and was left as committed. I re-ran the audit (all checks pass) and the tests (33 pass). I also checked every number in REPORT §11.8 against the tables.

### Decisions applied

| ID | Applied as |
|---|---|
| R-52 | No CI anywhere in Track R. Brackets are labelled "range over 5 seeds" in every table, REPORT §11 and the verdict |
| R-53 | **Computed on the recorded folds.** Persistence is scored on the outer test indices saved with the reproduction's tasks, at L0 and L1 (`persistence_fold_rows`). Phase 1 logged persistence only as pooled rows per (sector, seed), so it could not be re-read per fold; it serves as a cross-check instead. It is the floor row in `phase4_trackR.md` and the by-metric view at L0 and L1. Every model is compared with it in `phase4_trackR_vs_persistence.csv` |
| R-54 | Screening raw files committed (`6c19fd5`). Post hoc table `phase4_posthoc_screen{,_summary}.csv` and the selection check `phase4_posthoc_selection.csv`, labelled "post hoc, descriptive; does not change the verdict". **Deviation, see below** |
| R-55 | Every caption states the aggregation: "mean" = unweighted over the 5 sectors. Footnote and `phase4_pooled_reconciliation.csv` reconcile 2.182 → 3.465 with 1.516 → 2.149 |
| R-56 | Brackets filled and checked. **Sentence 2 rewritten, sentences 1 and 3 amended (flagged below)** |
| R-57 | REPORT §11: 11.1 purpose · 11.2 protocol, dataset version and flaws · 11.3 run · 11.4 screening disclosure with the R-54 table · 11.5 main table with the paper and persistence · 11.6 L1 robustness and ET vs persistence · 11.7 S3 · 11.8 verdict · 11.9 claims · footnote (R-55). Design choices in D-50 |

### Flagged changes (R-54, R-56)
1. **R-54: one seed, not five.**
   - **Why.** The screen ran **outer seed 42 only** (D-41: 1,700 tasks, all seed 42), so "mean and range over 5 seeds" does not exist for the 66 screened candidates. Producing it would need re-running, which is not allowed.
   - **Substitute (D-50(2)), part 1.** Per candidate: the seed-42 difference against the reproduction in each sector, its unweighted mean and range over the 5 sectors, and "better in all 5 sectors".
   - **Substitute, part 2.** A selection check on the 5 finalists in the 5-seed finals. Seed 42 = the folds the screen chose on; seeds 43–46 = folds it did not see.
2. **R-56 sentence 2: "no model has skill in S3" contradicts R-53.**
   - By the project's definition of skill (R-13: 1 − MAE / MAE_persistence), ET's S3 skill at L1 is **+0.295**, and on the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h) every model beats persistence in S3 in all 5 seeds.
   - Kept: "R² < 0" (true for every model, persistence included), now worded "no model explains the variance".
   - Added: the R-53 persistence result.
3. **R-56 sentence 3: qualified, not reversed.** R-54 finds the finalists' margins on the four unseen seeds as large as on the selection seed or larger, so there is no sign that choosing on the seed-42 folds inflated them. The sentence now says the finalists were chosen "on these same data" and reports that check. It also adds how much of the margin purging removes: 61 % of ET's, 82 % of XGB's.
4. **R-56 sentence 1:** "(unweighted over sectors)" added after "mean MAE" (R-55).

### Verdict (R-56, as in REPORT §11.8)
1. Under the paper's own protocol (published target, 3-day stratified group CV, 5 seeds), all five of our finalists have lower MAE than our reproduction of Adamo's XGBoost in every sector and every seed. The best, Extra Trees with past-data features (ET-level-F1), lowers mean MAE (unweighted over sectors) from 2.182 to 1.353 % VWC (−38.0 %; range over 5 seeds −0.911 to −0.777).
2. When neighbouring 3-day blocks are purged from the CV, the margin falls to −0.327 % VWC (−9.4 %) and holds in all 5 seeds only in S2, S4 and S5. In S3 no model explains the variance (R² < 0, persistence included). On the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h), where persistence is a weak floor, ET-level-F1 still beats persistence in all five sectors and all 5 seeds (skill 0.30 to 0.64).
3. Most of this advantage comes from the same CV leak that inflates the published scores: 61 % of ET's L0 margin and 82 % of XGB's disappear under purging. The finalists were also chosen on these same data, although the post hoc check finds their margins on the four seeds not used for selection as large as on the selection seed. The leak-free Track M comparison therefore remains our main result: our best model is significantly more accurate than the strongest Adamo-type model but not distinguishable from persistence.

**How the brackets were filled.**
- −38.0 % = 1.353 / 2.182 − 1.
- −9.4 % = −0.327 / 3.465, relative to the reproduction's L1 MAE.
- 61 % and 82 % = 1 − retained (0.395 and 0.178; `phase4_trackR_L1_robustness.csv`).
- Skill 0.295–0.642 (`phase4_trackR_vs_persistence.csv`).

### R-53: persistence [phase4_persistence_check, phase4_trackR_vs_persistence]
Cross-checks of the computed persistence (max |difference|):

| level | reference | compared | max_abs_diff_MAE | max_abs_diff_R2 | max_abs_diff_F1_macro | max_abs_diff_Accuracy |
|---|---|---|---|---|---|---|
| L0 | Phase 4 L0 recorded persistence tasks, per fold | 125 | 0 | 0 | 0 | 0 |
| L0 | Phase 1 results.csv pooled out-of-fold rows, per (sector, seed) | 25 | 0 | 0 | 0 | 0 |
| L1 | Phase 1 results.csv pooled out-of-fold rows, per (sector, seed) | 25 | 0 | 0 | 0 | 0 |

ET-level-F1 against persistence at L1, on the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h). Every sector, every seed (the reproduction and XGB also beat persistence in all sectors at L1). On Track M's true 24-h target no model beat persistence (R-37):

| sector | MAE | MAE persistence | Δ vs persistence | range over 5 seeds | better than persistence in all 5 seeds | skill (1 − MAE/MAE_pers) |
|---|---|---|---|---|---|---|
| 1 | 1.671 | 3.307 | -1.636 | [-1.933, -1.426] | yes | 0.495 |
| 2 | 0.7 | 1.953 | -1.253 | [-1.262, -1.234] | yes | 0.642 |
| 3 | 9.348 | 13.25 | -3.902 | [-4.391, -3.544] | yes | 0.295 |
| 4 | 1.93 | 3.198 | -1.268 | [-1.305, -1.231] | yes | 0.396 |
| 5 | 2.041 | 4.074 | -2.034 | [-2.304, -1.745] | yes | 0.499 |

### R-54: post hoc, descriptive; does not change the verdict [phase4_posthoc_screen_summary, phase4_posthoc_selection]
Seed-42 L0 difference against the reproduction; "mean" = unweighted over the 5 sectors. ET and RF use their re-screen scores (the ones that chose the finalists).

| group | candidates | mean Δ < 0 | better in all 5 sectors (seed 42) | median mean Δ | best mean Δ | worst mean Δ |
|---|---|---|---|---|---|---|
| all screened | 66 | 20 | 15 | 0.187 | -0.806 | 5.024 |
| F0 | 33 | 2 | 1 | 0.221 | -0.192 | 5.024 |
| F1 | 33 | 18 | 14 | -0.165 | -0.806 | 2.338 |
| F1 excluding the 5 finalists | 28 | 13 | 9 | 0.16 | -0.533 | 2.338 |

- **The typical candidate.** The median screened candidate is worse than the reproduction (+0.187 % VWC). Only 15 of 66 beat it in all 5 sectors, and 14 of those 15 use F1. The one F0 candidate is ET-level-F0 (−0.192).
- **The finalists' margin** is the top of a wide distribution, driven by the F1 features.

Selection check: finalists' mean Δ in the L0 finals (30 trials), on the seed the screen chose on and on the other four:

| configuration | screen Δ seed 42 (10 trials) | finals Δ seed 42 (30 trials) | finals Δ seeds 43-46, mean | finals Δ seeds 43-46, range |
|---|---|---|---|---|
| et \| level \| F1 | -0.806 | -0.793 | -0.838 | [-0.911, -0.777] |
| rf \| level \| F1 | -0.558 | -0.494 | -0.542 | [-0.603, -0.516] |
| hgb_mono \| level \| F1 | -0.548 | -0.556 | -0.647 | [-0.691, -0.576] |
| xgb \| level \| F1 | -0.538 | -0.57 | -0.673 | [-0.777, -0.597] |
| lgbm \| level \| F1 | -0.533 | -0.557 | -0.596 | [-0.653, -0.547] |

### R-55: unweighted vs pooled [phase4_pooled_reconciliation]
| level | model | unweighted mean over sectors (Phase 4 tables) | row-weighted mean of the per-sector MAEs | pooled out-of-fold, all rows (computed here) | pooled, Phase 1 ladder (Checkpoint 1) | MAE S1 | MAE S2 | MAE S3 | MAE S4 | MAE S5 |
|---|---|---|---|---|---|---|---|---|---|---|
| L0 | Adamo reproduction | 2.182 | 1.526 | 1.516 | 1.516 | 1.192 | 0.765 | 5.231 | 1.764 | 1.958 |
| L0 | persistence | 5.156 | 3.363 | 3.349 | 3.349 | 3.307 | 1.953 | 13.25 | 3.198 | 4.074 |
| L1 | Adamo reproduction | 3.465 | 2.155 | 2.149 | 2.149 | 2.017 | 0.952 | 9.415 | 2.281 | 2.66 |
| L1 | persistence | 5.156 | 3.363 | 3.349 | 3.349 | 3.307 | 1.953 | 13.25 | 3.198 | 4.074 |

- **Same predictions, same folds; only the weighting differs.**
- **Pooled weighting.** Recomputed from the Phase 4 prediction files, the pooled (row-weighted) values equal the Checkpoint 1 ladder (1.516, 2.149).
- **S3's weight.** S3 (1,118 of 47,068 rows) has the largest error: it counts 1/5 in the unweighted mean and about 2 % in the pooled one.

### New or changed tables
- New: `phase4_persistence_check.csv`, `phase4_trackR_vs_persistence.csv`, `phase4_posthoc_screen.csv`, `phase4_posthoc_screen_summary.csv`, `phase4_posthoc_selection.csv`, `phase4_pooled_reconciliation.csv`.
- Changed:
  - `phase4_trackR.{md,csv}`, `phase4_trackR_by_metric.md`, `phase4_trackR_paired*.csv`, `phase4_trackR_wins.csv`: persistence rows at L1, captions.
  - Figure `phase4_trackR_mae`: persistence added to the L1 panel.

### Anything suspicious
- **Nothing new.** Computed persistence equals the recorded persistence and the Phase 1 rows exactly (max |difference| 0).
- **Persistence is a weak floor on this target, the opposite of Track M.** Persistence MAE is 1.953–13.250 % VWC per sector on Track R (L0 = L1), so "beats persistence" on the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h) is weak evidence. This is stated in REPORT §11.7 and §11.9.

### Commands
```
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage tables   # every Phase 4 table, R-53 ... R-55 included (~1 min)
.\.venv\Scripts\python.exe -m src.evaluation.phase4_audit --config configs/phase4.yaml
.\.venv\Scripts\python.exe -m pytest tests
```

### Open questions for the reviewer
1. Accept the R-54 substitution (one seed, ranges over sectors, plus the seed 42 vs 43–46 selection check)? The alternative, 5 seeds for all 66 candidates, would need a new screening run.
2. Accept the rewritten sentence 2 and the qualified sentences 1 and 3 of the verdict?

### What I plan next (after approval)
- Tag `v1.1-trackR` locally on the approved commit.
- Push nothing until you write "push approved".

---

## Checkpoint 4b: R-51 finals finished, Track R tables (2026-12-08)

The R-51 chain ran as one standalone process from 05:59:12 to 20:47:15 Cairo time, 14.8 h in total. It ended with `CHAIN DONE`, completed 1,375 / 1,375 tasks, had no safety-cap hits and wrote no `cap_hits.jsonl`. Nothing was re-run. **No Phase 3 file and no test_log row was read or written. Nothing is tagged or pushed.**

### Draft verdict (R-37 style, Track R only)
1. "Under the paper's own protocol (Track R, L0, nested CV), every finalist beats the Adamo reproduction on MAE in all 5 sectors and all 5 seeds. The best, ET-level-F1, lowers the mean per-sector MAE from 2.182 to 1.353 % VWC (paired difference −0.829, range over seeds [−0.911, −0.777]; 5 of 5 sectors)."
2. "Under purged CV (L1), ET's advantage falls to −0.327 ([−0.495, −0.193]), 39 % of its L0 margin, and holds in all 5 seeds in 3 of 5 sectors. XGB-level-F1 keeps −0.116 ([−0.177, −0.047]), 18 % of its margin, also in 3 of 5 sectors."
3. "So the F1 models beat the reproduction under the paper's protocol, but most of the L0 margin is the CV leak. This does not change the Track M verdict (R-37), which remains the more reliable test."

- **No confidence interval** (D-49(2)). The R-45 rule is "better in all 5 seeds, paired". The bracket is the range of the 5 seed-level differences, not a CI. The five seeds re-split the same rows, so they are not independent samples.

### Honest wording on the protocol (R-47)
- **The target is the paper's row-window mean.** On these files it can span far more than 24 h (Phase 1, §4). It is not the 24-h-ahead moisture that an irrigation decision needs.
- **The paper's CV leaks.** With 3-day groups assigned at random, test rows sit next to training rows. Purging (L1) raises the reproduction's mean MAE from 2.182 to 3.465 (× 1.59); in S3 it goes from 5.231 to 9.415. The paper's Table 3 values were produced under the leaky protocol (as far as the paper describes it).
- **R² mostly measures the season contrast.** Once purged, S3 R² is negative for every model (reproduction −0.252, ET −0.151, XGB −0.180).
- **Track R has no test set.** All numbers here are CV estimates. The finalists were also selected on CV folds that overlap the reported ones (see the screening disclosure below).
- **Persistence.**
  - On this row-window target, persistence is far worse than every model: mean MAE 5.156 at L0, and its L1 scores equal its L0 scores (D-49(5)).
  - On Track M's true 24-h target, persistence was the model nobody beat (R-37).
  - The Track R ranking therefore says more about the target and the CV than about usefulness for irrigation.
- **No candidate or sector was dropped.**

### What I did
- **(1a) Completeness**, `src/evaluation/phase4_audit.py`, read-only:
  - Every expected task was found exactly once: 250 / 875 / 250 per step.
  - No missing, duplicated or extra records; every metric is finite.
  - Every task ran its 30 trials (the linear model 1); no re-runs.
  - Every prediction file was re-scored and equals the recorded metrics (tolerance 1e-9).
  - Per (configuration, sector, seed), the 5 outer test folds partition the rows.
  - All configurations share identical outer test folds, so the comparison is paired.
- **(1b) Reuse.**
  - **What was reused.** The 125 step-3 tasks reused from step 1 are the **Adamo reproduction L1 tasks** (5 sectors × 5 seeds × 5 folds). Step 3 ran only the 125 XGB-level-F1 tasks; `L1/progress.log` shows "250 tasks, 125 already done, 125 to run".
  - **Task specification.** Step 1's and step 3's specifications are equal for all 125: algorithm, target, features, sector, seed, fold, trials 0, no cap.
  - **Folds.** The purged outer folds were recomputed with the current code and equal the recorded ones: test indices, training and test row counts, all 125.
  - **Data.** The SHA-256 of the 5 published preprocessed files (the only inputs of the F0 reproduction) equals the R-48 manifest. The files were last modified on 2026-09-18, before the chain started.
  - **Code.** The chain started 10 s after commit `0b1aa08` (05:59:02), with no uncommitted change in `src/` or `configs/`. Every new results.csv row carries `git_commit = 0b1aa08`.
- **(1c) test_log.** `reports/test_log.csv` is byte-identical to tag `v1.0-adamo-comparison` (152 rows); no commit has touched it since.
- **Extra check.** The L0 and L1 outer test folds are identical (purging removes training rows only).
- **(1d) Commits** (not pushed):
  - `5ca05a4` raw results: `data/interim/phase4/{L0,L1}` (tasks.jsonl, 1,250 prediction files, progress logs) and the chain logs, force-added because `data/interim/` is ignored. Also results.csv (+250 rows: P4-L0 175, P4-L1 75; append-only, no duplicate run_id) and `phase4_final_rank.csv`.
  - `2620cb8` the audit script and its tables.
- **(2) Tables.** `--stage tables` (command below). The screening tables regenerate byte-identically. The reproduction again equals Phase 1 at screen, L0 and L1 (max |difference| ≤ 8.9e-16).
- **New in the tables module** (D-49):
  - RMSE next to the paper's four metrics.
  - Per-seed paired differences: `phase4_trackR_paired.csv` and `phase4_trackR_paired_MAE_wide.csv`.
  - L1 robustness: `phase4_trackR_L1_robustness.csv`.
  - Compact per-metric view: `phase4_trackR_by_metric.md`.
  - Run summary: `phase4_4b_runs.csv`.
- **Fixes found while building the tables.** All were caught before any number was reported, and no metric changed.
  - The final console echo of `--stage tables` crashed on "→" under the Windows cp1252 console. It now prints a plain ASCII line. This path is new: at 4a there were no L0/L1 rows.
  - `df_to_markdown` now escapes `|` in column headers as well as cells. Headers such as `et | level | F1` had split the columns.
  - The run summary first counted step 2's L0 tasks as "reused", because task keys do not contain the level. It now keys on (level, key).
- **Tests.** 33 pass (`pytest tests`).

### Raw-result checks [phase4_4b_audit, phase4_4b_audit_tasks]
| check | result |
|---|---|
| a. every expected task present exactly once, finite metrics, full trials, no re-run, prediction files consistent, folds partition the rows, identical (paired) outer test folds across configurations | pass |
| b. 125 step-3 tasks reused from step 1 (adamo_repro) | pass |
| c. reports/test_log.csv identical to tag v1.0-adamo-comparison | pass |
| extra. L0 and L1 outer test folds identical (125 reproduction folds) | pass |

| step | stage | level | expected_tasks | found | missing | duplicated | nonfinite_metric | trials_below_designed | reruns | pred_file_problems | metric_recompute_mismatch | units | units_folds_not_partition | test_folds_not_paired | records_in_file_not_in_any_step |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | robust_first | L1 | 250 | 250 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 0 |
| 2 | final | L0 | 875 | 875 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 175 | 0 | 0 | 0 |
| 3 | robust_top2 | L1 | 250 | 250 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 0 |

### Run summary [phase4_4b_runs]
| step | stage | level | configurations | tasks | tasks_run | tasks_reused | start | end | wall_h | cpu_h_of_tasks_run | trials_below_designed | reruns | cap_hits_file_lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | robust_first | L1 | Adamo reproduction, et \| level \| F1 | 250 | 250 | 0 | 2026-12-08 05:59:12 | 2026-12-08 07:12:34 | 1.22 | 4.87 | 0 | 0 | 0 |
| 2 | final | L0 | Adamo reproduction, et \| level \| F1, hgb_mono \| level \| F1, lgbm \| level \| F1, persistence, rf \| level \| F1, xgb \| level \| F1 | 875 | 875 | 0 | 2026-12-08 07:12:34 | 2026-12-08 20:03:17 | 12.85 | 51.34 | 0 | 0 | 0 |
| 3 | robust_top2 | L1 | Adamo reproduction, xgb \| level \| F1 | 250 | 125 | 125 | 2026-12-08 20:03:17 | 2026-12-08 20:47:15 | 0.73 | 2.92 | 0 | 0 | 0 |

Estimates given at R-51 launch (±30 %), against actual wall time:

| Step | Estimate | Actual | Difference |
|---|---|---|---|
| 1 | 2.1 h | 1.22 h | under |
| 2 | 10.1 h | 12.85 h | +27 %, inside ±30 % |
| 3 (XGB) | 0.9 h | 0.73 h | under |

Safety-cap hits: **none**. No `cap_hits.jsonl` in L0 or L1, 0 tasks below their designed trials, 0 re-runs. The step-2 CPU time includes the reproduction and persistence tasks, which take seconds each.

### Decisions R-48 to R-51 as applied

| ID | Applied as |
|---|---|
| R-48 | Outcome (a), D-45. Record versions 1 and 2 are byte-identical to our copy, so Phase 4 ran on our copy. The SHA-256 of the 5 preprocessed files was re-checked against the manifest at 4b |
| R-49 | Screen first, then Checkpoint 4a. Standalone, resumable stages (one record per task, flush + fsync, lock file, progress log), D-46. L1 robustness for the top 2 only, as amended by R-51 |
| R-50 | Re-screen of ET and RF before choosing the top 5 (D-47). Finals budget = 30 trials, no study cap. Per-trial safety cap 524 s with uncapped re-run: **never triggered**. 4 workers after the N-2 identity test |
| R-51 | One chained job (D-48). Step 1: L1 for ET-level-F1 + reproduction. Step 2: L0 for the 5 finalists + reproduction + persistence. Step 3: L1 for the rest of the L0-final top 2. **L0-final ranking** [phase4_final_rank]: ET 1.353 · XGB 1.530 · HGB-mono 1.553 · LightGBM 1.594 · RF 1.650. Step 3 therefore ran **XGB-level-F1** (L0-final rank 2; screen rank 4). RF went from screen rank 2 to L0-final rank 5 |

**New assumptions and deviations since 4a** (D-49):
1. RMSE was added to the tables; it is not one of the paper's metrics.
2. The verdict uses the seed range, not a CI.
3. Persistence's L1 scores equal its L0 scores by construction; it was not run under L1.
4. The raw interim files are committed.

No ASSUMPTIONS entry is new.

### Per sector, per metric: reproduction and finalists, mean ± std over 5 seeds [phase4_trackR_by_metric]
- **Cells.** `*` = better than the reproduction in all 5 seeds, on the same outer folds (R-45).
- **Paper row.** Table 3 (p. 11), **indicative** (R-22, R-45).
- **Units.** MAE and RMSE in % VWC.
- **Full table** with both columns per finalist: `phase4_trackR.md`.

#### L0: MAE

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| paper Table 3 (indicative) | 1.71 | 0.6 | 3.69 | 2.07 | 2.08 |
| Adamo reproduction | 1.192 ± 0.212 | 0.765 ± 0.013 | 5.231 ± 0.406 | 1.764 ± 0.055 | 1.958 ± 0.068 |
| et \| level \| F1 | 0.800 ± 0.103 * | 0.515 ± 0.011 * | 2.764 ± 0.165 * | 1.318 ± 0.068 * | 1.369 ± 0.165 * |
| rf \| level \| F1 | 0.699 ± 0.048 * | 0.504 ± 0.018 * | 3.908 ± 0.289 * | 1.373 ± 0.057 * | 1.765 ± 0.080 * |
| hgb_mono \| level \| F1 | 0.683 ± 0.054 * | 0.566 ± 0.021 * | 3.544 ± 0.280 * | 1.355 ± 0.043 * | 1.617 ± 0.133 * |
| xgb \| level \| F1 | 0.796 ± 0.092 * | 0.550 ± 0.030 * | 3.582 ± 0.318 * | 1.255 ± 0.069 * | 1.466 ± 0.127 * |
| lgbm \| level \| F1 | 0.819 ± 0.109 * | 0.563 ± 0.038 * | 3.583 ± 0.276 * | 1.327 ± 0.065 * | 1.677 ± 0.100 * |
| persistence | 3.307 ± 0.000 | 1.953 ± 0.001 | 13.250 ± 0.078 | 3.198 ± 0.008 | 4.074 ± 0.001 |

#### L0: RMSE

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| paper Table 3 (indicative) | not stated in the paper | not stated in the paper | not stated in the paper | not stated in the paper | not stated in the paper |
| Adamo reproduction | 2.649 ± 0.468 | 2.006 ± 0.019 | 6.835 ± 0.605 | 3.066 ± 0.056 | 3.325 ± 0.126 |
| et \| level \| F1 | 1.848 ± 0.156 * | 1.316 ± 0.031 * | 3.480 ± 0.196 * | 2.272 ± 0.046 * | 2.405 ± 0.253 * |
| rf \| level \| F1 | 1.442 ± 0.108 * | 1.185 ± 0.046 * | 4.961 ± 0.351 * | 2.337 ± 0.038 * | 3.419 ± 0.179 |
| hgb_mono \| level \| F1 | 1.349 ± 0.079 * | 1.396 ± 0.028 * | 4.558 ± 0.391 * | 2.197 ± 0.085 * | 2.920 ± 0.310 * |
| xgb \| level \| F1 | 1.531 ± 0.131 * | 1.379 ± 0.078 * | 4.581 ± 0.379 * | 2.078 ± 0.056 * | 2.521 ± 0.300 * |
| lgbm \| level \| F1 | 1.764 ± 0.171 * | 1.432 ± 0.110 * | 4.579 ± 0.360 * | 2.195 ± 0.048 * | 3.242 ± 0.322 |
| persistence | 6.143 ± 0.006 | 4.192 ± 0.001 | 16.274 ± 0.073 | 5.099 ± 0.005 | 6.372 ± 0.009 |

#### L0: R2

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| paper Table 3 (indicative) | 0.89 | 0.99 | 0.65 | 0.92 | 0.98 |
| Adamo reproduction | 0.957 ± 0.018 | 0.970 ± 0.001 | 0.510 ± 0.091 | 0.905 ± 0.003 | 0.977 ± 0.003 |
| et \| level \| F1 | 0.979 ± 0.003 * | 0.984 ± 0.001 * | 0.867 ± 0.020 * | 0.946 ± 0.004 * | 0.984 ± 0.007 |
| rf \| level \| F1 | 0.990 ± 0.002 * | 0.989 ± 0.001 * | 0.718 ± 0.055 * | 0.944 ± 0.003 * | 0.969 ± 0.008 |
| hgb_mono \| level \| F1 | 0.990 ± 0.001 * | 0.983 ± 0.001 * | 0.765 ± 0.048 * | 0.951 ± 0.005 * | 0.977 ± 0.008 |
| xgb \| level \| F1 | 0.988 ± 0.002 * | 0.983 ± 0.003 * | 0.764 ± 0.049 * | 0.957 ± 0.005 * | 0.988 ± 0.003 * |
| lgbm \| level \| F1 | 0.980 ± 0.004 * | 0.983 ± 0.003 * | 0.763 ± 0.053 * | 0.952 ± 0.001 * | 0.970 ± 0.012 |
| persistence | 0.817 ± 0.001 | 0.896 ± 0.001 | -1.704 ± 0.095 | 0.750 ± 0.005 | 0.933 ± 0.001 |

#### L0: F1_macro

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| paper Table 3 (indicative) | 0.97 | 0.97 | 0.66 | 0.92 | 0.98 |
| Adamo reproduction | 0.914 ± 0.008 | 0.890 ± 0.007 | 0.584 ± 0.023 | 0.725 ± 0.022 | 0.943 ± 0.002 |
| et \| level \| F1 | 0.959 ± 0.005 * | 0.892 ± 0.014 | 0.725 ± 0.020 * | 0.816 ± 0.005 * | 0.974 ± 0.005 * |
| rf \| level \| F1 | 0.969 ± 0.001 * | 0.937 ± 0.003 * | 0.665 ± 0.009 * | 0.812 ± 0.006 * | 0.974 ± 0.003 * |
| hgb_mono \| level \| F1 | 0.966 ± 0.003 * | 0.902 ± 0.008 * | 0.685 ± 0.009 * | 0.809 ± 0.014 * | 0.976 ± 0.007 * |
| xgb \| level \| F1 | 0.953 ± 0.022 | 0.910 ± 0.022 * | 0.669 ± 0.025 * | 0.798 ± 0.025 * | 0.976 ± 0.003 * |
| lgbm \| level \| F1 | 0.947 ± 0.023 * | 0.918 ± 0.007 * | 0.673 ± 0.027 * | 0.804 ± 0.009 * | 0.976 ± 0.002 * |
| persistence | 0.524 ± 0.001 | 0.597 ± 0.001 | 0.282 ± 0.002 | 0.389 ± 0.001 | 0.494 ± 0.000 |

#### L0: Accuracy

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| paper Table 3 (indicative) | 0.95 | 0.96 | 0.76 | 0.87 | 0.95 |
| Adamo reproduction | 0.925 ± 0.010 | 0.943 ± 0.005 | 0.701 ± 0.009 | 0.846 ± 0.008 | 0.939 ± 0.002 |
| et \| level \| F1 | 0.962 ± 0.004 * | 0.953 ± 0.004 * | 0.830 ± 0.020 * | 0.905 ± 0.005 * | 0.972 ± 0.004 * |
| rf \| level \| F1 | 0.973 ± 0.001 * | 0.972 ± 0.002 * | 0.776 ± 0.011 * | 0.897 ± 0.005 * | 0.974 ± 0.003 * |
| hgb_mono \| level \| F1 | 0.971 ± 0.002 * | 0.960 ± 0.001 * | 0.795 ± 0.015 * | 0.895 ± 0.008 * | 0.974 ± 0.006 * |
| xgb \| level \| F1 | 0.960 ± 0.015 * | 0.957 ± 0.012 | 0.782 ± 0.026 * | 0.892 ± 0.013 * | 0.974 ± 0.003 * |
| lgbm \| level \| F1 | 0.954 ± 0.017 * | 0.962 ± 0.001 * | 0.790 ± 0.020 * | 0.884 ± 0.011 * | 0.975 ± 0.003 * |
| persistence | 0.780 ± 0.000 | 0.879 ± 0.001 | 0.390 ± 0.004 | 0.679 ± 0.001 | 0.802 ± 0.000 |

#### L1: MAE

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Adamo reproduction | 2.017 ± 0.594 | 0.952 ± 0.025 | 9.415 ± 0.302 | 2.281 ± 0.108 | 2.660 ± 0.067 |
| et \| level \| F1 | 1.671 ± 0.188 | 0.700 ± 0.011 * | 9.348 ± 0.291 | 1.930 ± 0.028 * | 2.041 ± 0.251 * |
| xgb \| level \| F1 | 2.132 ± 0.405 | 0.787 ± 0.057 * | 9.175 ± 0.204 * | 2.230 ± 0.114 | 2.420 ± 0.159 * |

#### L1: RMSE

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Adamo reproduction | 4.396 ± 0.970 | 2.228 ± 0.032 | 11.956 ± 0.468 | 3.605 ± 0.117 | 5.053 ± 0.098 |
| et \| level \| F1 | 3.654 ± 0.274 | 1.702 ± 0.026 * | 11.404 ± 0.422 * | 3.140 ± 0.049 * | 4.120 ± 0.297 * |
| xgb \| level \| F1 | 4.284 ± 0.631 | 1.813 ± 0.158 * | 11.570 ± 0.514 | 3.324 ± 0.080 | 4.495 ± 0.195 * |

#### L1: R2

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Adamo reproduction | 0.874 ± 0.078 | 0.966 ± 0.001 | -0.252 ± 0.120 | 0.875 ± 0.007 | 0.945 ± 0.004 |
| et \| level \| F1 | 0.930 ± 0.010 | 0.978 ± 0.001 * | -0.151 ± 0.080 * | 0.903 ± 0.004 * | 0.961 ± 0.010 * |
| xgb \| level \| F1 | 0.862 ± 0.057 | 0.976 ± 0.004 * | -0.180 ± 0.119 | 0.888 ± 0.013 | 0.955 ± 0.007 * |

#### L1: F1_macro

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Adamo reproduction | 0.853 ± 0.035 | 0.865 ± 0.010 | 0.368 ± 0.015 | 0.616 ± 0.030 | 0.927 ± 0.003 |
| et \| level \| F1 | 0.927 ± 0.015 * | 0.846 ± 0.016 | 0.347 ± 0.057 | 0.698 ± 0.011 * | 0.928 ± 0.007 |
| xgb \| level \| F1 | 0.883 ± 0.020 * | 0.877 ± 0.015 | 0.379 ± 0.031 | 0.646 ± 0.023 | 0.939 ± 0.007 |

#### L1: Accuracy

| model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Adamo reproduction | 0.877 ± 0.029 | 0.926 ± 0.010 | 0.582 ± 0.013 | 0.806 ± 0.013 | 0.923 ± 0.003 |
| et \| level \| F1 | 0.936 ± 0.014 * | 0.935 ± 0.004 | 0.580 ± 0.026 | 0.822 ± 0.014 | 0.929 ± 0.007 |
| xgb \| level \| F1 | 0.884 ± 0.019 | 0.941 ± 0.010 * | 0.587 ± 0.033 | 0.786 ± 0.027 | 0.939 ± 0.007 * |

### Sectors won (better in all 5 seeds), per metric [phase4_trackR_wins]
| level | configuration | MAE | RMSE | R2 | F1_macro | Accuracy |
|---|---|---|---|---|---|---|
| L0 | et \| level \| F1 | 5 | 5 | 4 | 4 | 5 |
| L0 | hgb_mono \| level \| F1 | 5 | 5 | 4 | 5 | 5 |
| L0 | lgbm \| level \| F1 | 5 | 4 | 4 | 5 | 5 |
| L0 | persistence | 0 | 0 | 0 | 0 | 0 |
| L0 | rf \| level \| F1 | 5 | 4 | 4 | 5 | 5 |
| L0 | xgb \| level \| F1 | 5 | 5 | 5 | 4 | 4 |
| L1 | et \| level \| F1 | 3 | 4 | 4 | 2 | 1 |
| L1 | xgb \| level \| F1 | 3 | 2 | 2 | 1 | 2 |

### Paired MAE difference against the reproduction, per seed and per sector [phase4_trackR_paired_MAE_wide]
- Δ = finalist − reproduction (% VWC; negative = finalist better), on identical outer folds.
- Sector `mean` = the unweighted mean over the 5 sectors (the D-41 / D-48 scale).
- All 5 metrics are in `phase4_trackR_paired.csv`.

| level | configuration | sector | seed 42 | seed 43 | seed 44 | seed 45 | seed 46 | mean Δ | min Δ | max Δ | seeds better | better in all 5 seeds (R-45) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | et \| level \| F1 | 1 | -0.387 | -0.336 | -0.299 | -0.591 | -0.349 | -0.392 | -0.591 | -0.299 | 5/5 | yes |
| L0 | et \| level \| F1 | 2 | -0.256 | -0.246 | -0.244 | -0.259 | -0.245 | -0.25 | -0.259 | -0.244 | 5/5 | yes |
| L0 | et \| level \| F1 | 3 | -2.041 | -2.676 | -2.535 | -2.5 | -2.583 | -2.467 | -2.676 | -2.041 | 5/5 | yes |
| L0 | et \| level \| F1 | 4 | -0.414 | -0.516 | -0.474 | -0.366 | -0.46 | -0.446 | -0.516 | -0.366 | 5/5 | yes |
| L0 | et \| level \| F1 | 5 | -0.865 | -0.784 | -0.333 | -0.523 | -0.439 | -0.589 | -0.865 | -0.333 | 5/5 | yes |
| L0 | et \| level \| F1 | mean | -0.793 | -0.911 | -0.777 | -0.848 | -0.815 | -0.829 | -0.911 | -0.777 | 5/5 | yes |
| L0 | rf \| level \| F1 | 1 | -0.43 | -0.432 | -0.398 | -0.789 | -0.417 | -0.493 | -0.789 | -0.398 | 5/5 | yes |
| L0 | rf \| level \| F1 | 2 | -0.265 | -0.272 | -0.238 | -0.246 | -0.282 | -0.261 | -0.282 | -0.238 | 5/5 | yes |
| L0 | rf \| level \| F1 | 3 | -1.091 | -1.492 | -1.45 | -1.145 | -1.436 | -1.323 | -1.492 | -1.091 | 5/5 | yes |
| L0 | rf \| level \| F1 | 4 | -0.337 | -0.467 | -0.423 | -0.344 | -0.38 | -0.39 | -0.467 | -0.337 | 5/5 | yes |
| L0 | rf \| level \| F1 | 5 | -0.348 | -0.353 | -0.073 | -0.121 | -0.071 | -0.193 | -0.353 | -0.071 | 5/5 | yes |
| L0 | rf \| level \| F1 | mean | -0.494 | -0.603 | -0.516 | -0.529 | -0.517 | -0.532 | -0.603 | -0.494 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | 1 | -0.454 | -0.417 | -0.44 | -0.799 | -0.438 | -0.51 | -0.799 | -0.417 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | 2 | -0.205 | -0.194 | -0.164 | -0.188 | -0.242 | -0.199 | -0.242 | -0.164 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | 3 | -1.291 | -1.783 | -1.612 | -1.6 | -2.146 | -1.686 | -2.146 | -1.291 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | 4 | -0.327 | -0.458 | -0.461 | -0.425 | -0.373 | -0.409 | -0.461 | -0.327 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | 5 | -0.504 | -0.604 | -0.202 | -0.198 | -0.197 | -0.341 | -0.604 | -0.197 | 5/5 | yes |
| L0 | hgb_mono \| level \| F1 | mean | -0.556 | -0.691 | -0.576 | -0.642 | -0.679 | -0.629 | -0.691 | -0.556 | 5/5 | yes |
| L0 | xgb \| level \| F1 | 1 | -0.365 | -0.328 | -0.337 | -0.615 | -0.334 | -0.396 | -0.615 | -0.328 | 5/5 | yes |
| L0 | xgb \| level \| F1 | 2 | -0.227 | -0.236 | -0.207 | -0.173 | -0.228 | -0.214 | -0.236 | -0.173 | 5/5 | yes |
| L0 | xgb \| level \| F1 | 3 | -1.368 | -2.021 | -1.595 | -1.373 | -1.888 | -1.649 | -2.021 | -1.368 | 5/5 | yes |
| L0 | xgb \| level \| F1 | 4 | -0.445 | -0.53 | -0.543 | -0.411 | -0.616 | -0.509 | -0.616 | -0.411 | 5/5 | yes |
| L0 | xgb \| level \| F1 | 5 | -0.446 | -0.77 | -0.449 | -0.415 | -0.383 | -0.492 | -0.77 | -0.383 | 5/5 | yes |
| L0 | xgb \| level \| F1 | mean | -0.57 | -0.777 | -0.626 | -0.597 | -0.69 | -0.652 | -0.777 | -0.57 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | 1 | -0.318 | -0.242 | -0.316 | -0.579 | -0.412 | -0.374 | -0.579 | -0.242 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | 2 | -0.192 | -0.212 | -0.141 | -0.198 | -0.264 | -0.201 | -0.264 | -0.141 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | 3 | -1.307 | -2.014 | -1.645 | -1.407 | -1.866 | -1.648 | -2.014 | -1.307 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | 4 | -0.454 | -0.403 | -0.464 | -0.403 | -0.458 | -0.436 | -0.464 | -0.403 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | 5 | -0.515 | -0.395 | -0.168 | -0.171 | -0.16 | -0.282 | -0.515 | -0.16 | 5/5 | yes |
| L0 | lgbm \| level \| F1 | mean | -0.557 | -0.653 | -0.547 | -0.552 | -0.632 | -0.588 | -0.653 | -0.547 | 5/5 | yes |
| L0 | persistence | 1 | 2.203 | 2.211 | 2.237 | 1.737 | 2.185 | 2.115 | 1.737 | 2.237 | 0/5 | no |
| L0 | persistence | 2 | 1.18 | 1.203 | 1.202 | 1.182 | 1.175 | 1.188 | 1.175 | 1.203 | 0/5 | no |
| L0 | persistence | 3 | 8.877 | 7.707 | 7.823 | 7.869 | 7.82 | 8.019 | 7.707 | 8.877 | 0/5 | no |
| L0 | persistence | 4 | 1.521 | 1.426 | 1.405 | 1.417 | 1.404 | 1.435 | 1.404 | 1.521 | 0/5 | no |
| L0 | persistence | 5 | 2.039 | 2.046 | 2.168 | 2.172 | 2.153 | 2.116 | 2.039 | 2.172 | 0/5 | no |
| L0 | persistence | mean | 3.164 | 2.919 | 2.967 | 2.875 | 2.947 | 2.975 | 2.875 | 3.164 | 0/5 | no |
| L1 | et \| level \| F1 | 1 | -0.209 | 0.028 | -0.317 | -1.141 | -0.093 | -0.346 | -1.141 | 0.028 | 4/5 | no |
| L1 | et \| level \| F1 | 2 | -0.266 | -0.217 | -0.264 | -0.274 | -0.239 | -0.252 | -0.274 | -0.217 | 5/5 | yes |
| L1 | et \| level \| F1 | 3 | -0.881 | 0.439 | -0.042 | 0.285 | -0.14 | -0.068 | -0.881 | 0.439 | 3/5 | no |
| L1 | et \| level \| F1 | 4 | -0.304 | -0.407 | -0.471 | -0.161 | -0.411 | -0.351 | -0.471 | -0.161 | 5/5 | yes |
| L1 | et \| level \| F1 | 5 | -0.815 | -0.807 | -0.513 | -0.579 | -0.382 | -0.619 | -0.815 | -0.382 | 5/5 | yes |
| L1 | et \| level \| F1 | mean | -0.495 | -0.193 | -0.321 | -0.374 | -0.253 | -0.327 | -0.495 | -0.193 | 5/5 | yes |
| L1 | xgb \| level \| F1 | 1 | 0.194 | 0.44 | -0.034 | -0.248 | 0.221 | 0.115 | -0.248 | 0.44 | 2/5 | no |
| L1 | xgb \| level \| F1 | 2 | -0.261 | -0.105 | -0.192 | -0.16 | -0.103 | -0.164 | -0.261 | -0.103 | 5/5 | yes |
| L1 | xgb \| level \| F1 | 3 | -0.391 | -0.138 | -0.262 | -0.318 | -0.096 | -0.241 | -0.391 | -0.096 | 5/5 | yes |
| L1 | xgb \| level \| F1 | 4 | -0.105 | -0.141 | -0.224 | 0.273 | -0.057 | -0.051 | -0.224 | 0.273 | 4/5 | no |
| L1 | xgb \| level \| F1 | 5 | -0.325 | -0.356 | -0.158 | -0.162 | -0.199 | -0.24 | -0.356 | -0.158 | 5/5 | yes |
| L1 | xgb \| level \| F1 | mean | -0.177 | -0.06 | -0.174 | -0.123 | -0.047 | -0.116 | -0.177 | -0.047 | 5/5 | yes |

- **R-45 at L0.** Every finalist is better in all 5 seeds in **all 5 sectors** on MAE.
- **R-45 at L1.**
  - ET is better in all 5 seeds in S2, S4 and S5. In S1 it is better in 4 of 5 seeds (seed 43: +0.028). In S3, 3 of 5.
  - XGB is better in all 5 seeds in S2, S3 and S5. In S4, 4 of 5. In S1, 2 of 5 (mean +0.115, worse).
  - On the sector mean, both are better in all 5 seeds.

### Our values next to the paper's Table 3 (indicative)
The paper rows are in the per-metric tables above. On MAE:
- **Reproduction:**
  - Below the paper's value in S1 (1.192 vs 1.71), S4 (1.764 vs 2.07) and S5 (1.958 vs 2.08).
  - Above it in S2 (0.765 vs 0.60) and S3 (5.231 vs 3.69).
- **The 5 L0 finalists:**
  - Below the paper's value in S1, S2, S4 and S5.
  - In S3 four of them are below 3.69; RF is not (3.908).
- **Classification metrics.** On F1-macro, the paper's values stay above every one of ours in S1 (0.97), S2 (0.97) and S4 (0.92).
- **Why this is indicative.** The paper does not state its hyperparameters or CV details. The published files also differ from the data the paper describes (N-3). This comparison cannot show that we beat the paper.

### L1 robustness (R-46): does the L0 advantage survive purged CV? [phase4_trackR_L1_robustness]
| configuration | sector | repro MAE L0 | MAE L0 | Δ L0 | better all 5 seeds L0 | repro MAE L1 | MAE L1 | Δ L1 | better all 5 seeds L1 | Δ L1 range over seeds | retained (Δ L1 / Δ L0) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| et \| level \| F1 | 1 | 1.192 | 0.8 | -0.392 | yes | 2.017 | 1.671 | -0.346 | no (4/5) | [-1.141, +0.028] | 0.883 |
| et \| level \| F1 | 2 | 0.765 | 0.515 | -0.25 | yes | 0.952 | 0.7 | -0.252 | yes | [-0.274, -0.217] | 1.008 |
| et \| level \| F1 | 3 | 5.231 | 2.764 | -2.467 | yes | 9.415 | 9.348 | -0.068 | no (3/5) | [-0.881, +0.439] | 0.027 |
| et \| level \| F1 | 4 | 1.764 | 1.318 | -0.446 | yes | 2.281 | 1.93 | -0.351 | yes | [-0.471, -0.161] | 0.787 |
| et \| level \| F1 | 5 | 1.958 | 1.369 | -0.589 | yes | 2.66 | 2.041 | -0.619 | yes | [-0.815, -0.382] | 1.052 |
| et \| level \| F1 | mean | 2.182 | 1.353 | -0.829 | yes | 3.465 | 3.138 | -0.327 | yes | [-0.495, -0.193] | 0.395 |
| xgb \| level \| F1 | 1 | 1.192 | 0.796 | -0.396 | yes | 2.017 | 2.132 | 0.115 | no (2/5) | [-0.248, +0.440] | -0.289 |
| xgb \| level \| F1 | 2 | 0.765 | 0.55 | -0.214 | yes | 0.952 | 0.787 | -0.164 | yes | [-0.261, -0.103] | 0.767 |
| xgb \| level \| F1 | 3 | 5.231 | 3.582 | -1.649 | yes | 9.415 | 9.175 | -0.241 | yes | [-0.391, -0.096] | 0.146 |
| xgb \| level \| F1 | 4 | 1.764 | 1.255 | -0.509 | yes | 2.281 | 2.23 | -0.051 | no (4/5) | [-0.224, +0.273] | 0.1 |
| xgb \| level \| F1 | 5 | 1.958 | 1.466 | -0.492 | yes | 2.66 | 2.42 | -0.24 | yes | [-0.356, -0.158] | 0.488 |
| xgb \| level \| F1 | mean | 2.182 | 1.53 | -0.652 | yes | 3.465 | 3.349 | -0.116 | yes | [-0.177, -0.047] | 0.178 |

- **ET-level-F1.**
  - Overall: about 39 % of the L0 margin survives (−0.829 → −0.327).
  - S2, S4, S5: the margin survives almost fully (retained 1.01, 0.79, 1.05); better in all 5 seeds.
  - S3: it almost vanishes (−2.467 → −0.068; 3 of 5 seeds). S3 is the potted, soilless sector, where every model fails under L1 (MAE ≈ 9.2–9.4, R² < 0).
  - S1: it largely survives on average (−0.346) but not in every seed.
- **XGB-level-F1.**
  - Overall: only 18 % survives (−0.652 → −0.116).
  - S1: the margin reverses (+0.115).
  - S3, S4: it shrinks to 15 % and 10 % of the L0 margin.
- **Answer.** Partly. Under purging, a real but much smaller F1 advantage remains for ET in 3 sectors and for XGB in 3 sectors. Most of the L0 margin, especially in S3, came from training rows that overlap the test windows.
- **What is not shown.** This is still Track R's row-window target with random 3-day groups. It does not show that the F1 models beat persistence on the true 24-h target. On Track M they did not (R-37).

### Screening disclosure (R-44)
- **Screened.** 66 configurations (`phase4_screen_rank.csv`), plus the reproduction and persistence as references, over 1,700 screen tasks.
  - Algorithms: 16 Stage A algorithms × {level, Δ} × {F0, F1}, plus the hybrid × {F0, F1}.
  - Budget: outer seed 42, 10 inner trials, L0.
- **Re-screened (R-50).** ET-level-F1 and RF-level-F1, with full trials. 11 other capped configurations are labelled "under-tuned in screening".
- **The top 5** are the best 5 by seed-42 mean per-sector MAE. They are all F1 and all level-target.
- **How ET-level-F1 was picked for L1.** It ranked 1st in the screen and the re-screen (1.213), and R-51 step 1 named it in advance.
- **How XGB-level-F1 was picked for L1.** It ranked 2nd in the **L0 finals** (1.530); its screen rank was 4. That ranking uses the same 5-seed L0 results reported above.
- **Optimism.**
  - The seed-42 screening folds are the seed-42 outer folds of the finals, so the finalists were chosen on part of the data they are scored on.
  - The L1 candidates were chosen on L0 results.
  - Both effects make the finalists look slightly better than they would on new data, as did the paper's choice of XGBoost. The L1 numbers are less affected, because L1 was never used for any choice.

### New figure
- `reports/figures/phase4_trackR_mae.{png,pdf}`: MAE per sector, mean ± std over 5 seeds.
  - Left panel: L0, with the 5 finalists, the reproduction, persistence and the paper's Table 3 markers.
  - Right panel: L1, with ET, XGB and the reproduction.

### Anything suspicious
- **The L0 margins are large.** They run from 10 % to 47 % of the reproduction's MAE, per finalist and sector. As flagged at 4a, they were not evidence on their own. L1 cuts the overall margin to 39 % (ET) and 18 % (XGB) of its L0 size; per sector the L1 margins run from 26 % better to 6 % worse.
- **S3 under L1:**
  - MAE about 9.4 % VWC and R² below 0 for all three models.
  - The reproduction's L0 R² of 0.510 was therefore almost entirely season contrast plus leak.
  - Not a code error: the folds are identical to Phase 1's L1 folds, and the reproduction's L1 numbers equal Phase 1's.
- **The reproduction's L1 S1 std is large** (MAE 2.017 ± 0.594). ET's S1 difference ranges from −1.141 (seed 45) to +0.028 (seed 43), so S1 is seed-sensitive.
- **The L0-final ranking differs from the screen ranking.** RF went from 2 to 5 and XGB from 4 to 2. One seed and 10 trials were a noisy screen; this is why R-51 defined "top 2" on the L0 finals.

### Commands
```
.\.venv\Scripts\python.exe -m src.evaluation.phase4_audit --config configs/phase4.yaml   # checks 1a-1c (read-only, ~30 s)
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage tables   # every 4b table + figure (~15 s)
.\.venv\Scripts\python.exe -m pytest tests
```

### Open questions for the reviewer
1. Approve the draft verdict wording, or should Track R carry its own CI? If so, I propose a bootstrap over 3-day groups of the pooled out-of-fold predictions. It would be new and is not pre-set.
2. D-44 asks for a Phase 4 section in REPORT.md (and DEFENSE_NOTES). Should I write it after this review and before tagging `v1.1-trackR`?
3. Should the screen and re-screen raw files (`data/interim/phase4/{screen,rescreen,identity}`, about 29 MB) also be committed, so all of Phase 4 can be checked from git?

### What I plan next (after approval)
- Write the REPORT.md Phase 4 section, DEFENSE_NOTES additions and the R-47 wording, from these tables only.
- Tag `v1.1-trackR` locally.
- Push nothing until "push approved".

---

## R-51: finals launched as one chained job (2026-12-08)

R-51 and its implementation D-48 were committed in `1b38258` before any code changed.

**Code:** new stages `robust_first`, `robust_top2`, `finals_chain`, and the L0-final ranking (`phase4_final_rank.csv`, D-48); `l1_first: [et, level, F1]` in the config. Two new tests: ranking and tie-break, refusal on an incomplete L0, step-3 selection, step-1 task list. 33 tests pass.

### Estimated time per step
- **Basis:** `phase4_finals_estimate.csv`; 30 trials, 4 workers, safety cap 524 s.
- **Uncertainty:** ±30 %.
- **L1 timings:** taken from L0. Purged training sets are smaller, so L1 should take slightly less.

| Step | Work | Tasks | Estimate |
|---|---|---|---|
| 1 | L1: ET-level-F1 + reproduction | 250 | ≈ 2.1 h |
| 2 | L0: 5 finalists + reproduction + persistence | 875 | ≈ 10.1 h |
| 3 | L1: the L0-final top 2 minus ET | 125 per configuration | if RF (L0-final rank 2, as in the screen): ≈ 6.1 h; HGB-mono ≈ 0.7 h; XGB ≈ 0.9 h; LightGBM ≈ 0.3 h; if ET drops out of the top 2, two configurations (at most RF + XGB ≈ 7.0 h) |
| **Total** | | | **≈ 18.3 h** if step 3 = RF; range ≈ 12.5–19.2 h |

### Commands
- **Progress** (from any PowerShell window in the project folder):
  ```
  .\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage status --of finals_chain
  Get-Content data\interim\phase4\finals_chain.log -Tail 10
  Get-Content data\interim\phase4\L1\progress.log -Tail 5 -Wait    # step 1 / step 3 (use L0 for step 2)
  ```
- **Resume** after a stop, crash or reboot; finished tasks and steps are skipped:
  ```
  .\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage finals_chain
  ```
- **Stop:** `Stop-Process -Id <PID shown by status>`.
- **Output:**
  - The job's console output goes to `data\interim\phase4\finals_chain_stdout.log`.
  - When the chain log says `CHAIN DONE`, open a new session: `--stage tables`, then CHECKPOINT 4b.

---

## Checkpoint 4a: screen + R-50 re-screen finished, top 5 proposed, finals not started (2026-12-08)

D-47 approved by the member. No finals task has run. No Phase 3 file and no test_log row was read or written.

### What I did
- **Screen:** 1,700 / 1,700 tasks, finished 7 Dec 23:52.
- **R-50 re-screen** of ET-level-F1 and RF-level-F1:
  - 50 / 50 tasks, 4 workers, finished 8 Dec 03:33 after 33.1 min.
  - **0 re-screen tasks stopped at the cap**; every task ran its full 10 trials (50/50 per sector).
  - 10 results.csv rows, level `rescreen`.
- **Ranking:** `--stage rank` → `phase4_screen_rank.csv`, `phase4_finalists.csv`.
- **Tables:** `--stage tables` → `phase4_screen.{csv,md}`, `phase4_screen_capped.csv`, `phase4_repro_check.csv`, plus the new 4a extras `phase4_4a_top5_margins.csv` and `phase4_4a_xgb_decomposition.csv`.
- **Reproduction check:** the Phase 4 reproduction equals Phase 1 (max |difference| 8.9e-16 in MAE).
- **Finals estimate:** `--stage estimate` → `phase4_finals_estimate{,_summary}.csv`.
- **Safety cap:** `final_safety_cap_s: 524` set in `configs/phase4.yaml` = 5 × the longest trial, 104.73 s, rounded up (D-47(3)).
- **Fix:** `df_to_markdown` (`src/data/audit.py`) now escapes `|` inside cells. Configuration names such as `et | level | F1` had been splitting the columns of the markdown tables. Only rendering changes; no number changes.
- 31 tests pass.

### Re-screen outcome (R-50)

| Configuration | Screen score (capped) | Re-screen score (full 10 trials) | Rank before → after |
|---|---|---|---|
| ET-level-F1 | 1.213 (6 tasks stopped at 7–8 trials) | **1.213, identical** | 1 → 1 |
| RF-level-F1 | 1.479 (20 tasks stopped at 3 trials) | **1.461** | 3 → 2 |

- **Why ET is identical (checked, not a cache error).**
  - Optuna's `TPESampler(seed=…)` uses its default 10 random start-up trials, so all 10 screening trials are seeded random draws, and the first 7–8 are the same in both runs.
  - In all 6 capped ET tasks the selected hyperparameters are identical in screen and re-screen. Trials 8–10 never beat the earlier best.
- **Top 5 for the finals** (`phase4_finalists.csv`):
  1. ET-level-F1
  2. RF-level-F1
  3. HGB-mono-level-F1
  4. XGB-level-F1
  5. LightGBM-level-F1
- 5th place = 1.485, so the R-50 band ends at 1.10 × 1.485 = 1.634.
- **Labelled "under-tuned in screening"** (capped, outside the band). Trials run are the mean per outer fold, out of 10:

| Rank | Configuration | Mean MAE | Capped tasks | Trials run |
|---|---|---|---|---|
| 15 | ET-Δ-F1 | 1.815 | 6 | 9.64 |
| 17 | RF-Δ-F1 | 1.836 | 20 | 4.40 |
| 19 | MLP-Δ-F1 | 1.919 | 18 | 8.64 |
| 23 | RF-level-F0 | 2.071 | 20 | 6.40 |
| 26 | MLP-Δ-F0 | 2.112 | 15 | 7.60 |
| 34 | RF-Δ-F0 | 2.213 | 20 | 5.52 |
| 35 | SVR-level-F1 | 2.214 | 15 | 6.92 |
| 38 | SVR-Δ-F1 | 2.308 | 15 | 6.80 |
| 40 | MLP-level-F0 | 2.357 | 5 | 9.52 |
| 50 | SVR-level-F0 | 2.684 | 15 | 7.12 |
| 53 | SVR-Δ-F0 | 2.899 | 15 | 7.88 |

### (1) Per-sector L0 margin of the top 5 against the reproduction [phase4_4a_top5_margins]

All values come from the screening level: L0 protocol, outer seed 42 only, 10 trials. They are indicative; the 5-seed finals decide.
- Δ = finalist MAE − reproduction MAE (% VWC), on the same outer folds; negative means the finalist is better.
- Reproduction MAE: S1 1.103 · S2 0.774 · S3 4.511 · S4 1.668 · S5 2.037 (mean 2.019).
- Persistence: mean 5.183.

| Rank | Configuration | Δ S1 | Δ S2 | Δ S3 | Δ S4 | Δ S5 | Mean Δ | Δ% range | Sectors better |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ET-level-F1 | −0.466 | −0.258 | −2.047 | −0.409 | −0.850 | −0.806 | −24 % to −45 % | 5 |
| 2 | RF-level-F1 | −0.471 | −0.290 | −1.136 | −0.328 | −0.567 | −0.558 | −20 % to −43 % | 5 |
| 3 | HGB-mono-level-F1 | −0.402 | −0.213 | −1.366 | −0.340 | −0.417 | −0.548 | −20 % to −36 % | 5 |
| 4 | XGB-level-F1 | −0.366 | −0.228 | −1.213 | −0.390 | −0.495 | −0.538 | −23 % to −33 % | 5 |
| 5 | LightGBM-level-F1 | −0.224 | −0.195 | −1.250 | −0.410 | −0.587 | −0.533 | −20 % to −29 % | 5 |

### (2) Flag: every top configuration uses F1, so the L1 purged check is decisive
- **The top 15 configurations all use F1.** The best F0 configuration is ET-level-F0 at rank 16 (1.827, against the reproduction's 2.019).
- **Why L0 cannot settle this.** Under L0, test rows sit beside training rows from the same days (3-day groups, random fold assignment). F1's lagged moisture and rolling windows describe the same stretch of the series that those neighbouring training rows cover. Part of F1's advantage may therefore be the CV leak, not real generalisation.
- **What L1 does.** L1 (D-43) purges every training row whose information interval overlaps a test row's. For F1 that interval starts at t − 26 h, so the purge covers the **feature windows as well as the target window**.
- **Consequence.** L1 is the decisive test of whether the F1 advantage is real. An advantage that holds under L0 but shrinks under L1 points to the leak.
- **Context.** On Track M (leak-free, chronological), persistence was not beaten (R-37).

### (3) XGBoost-F1 (finalist 4): the gain comes from the features, not the algorithm [phase4_4a_xgb_decomposition]

The reproduction is itself XGBoost on F0 (A-05), so the gain splits into a tuning step and a feature step:

| Step | Mean MAE | Change |
|---|---|---|
| Reproduction (XGB, F0, defaults + monotone) | 2.019 | — |
| XGB-level-F0, tuned | 2.006 | −0.013 (tuning; per sector between −0.174 and +0.109) |
| XGB-level-F1, tuned | 1.480 | −0.525 (F1 features; better in all 5 sectors) |

About 98 % of XGB-F1's gain over the reproduction comes from the F1 features. Because that gain is a feature effect, it carries the same L1 caveat as (2).

### Finals time estimate (R-50): 18.3 h, above the 14-h limit, so here are the options
- **Basis.**
  - The trial-count budget is 30 trials, with no binding cap and 4 workers.
  - Per-trial times are measured: re-screen timings for ET and RF, and screen timings × 0.56 (the measured 4-vs-7-worker ratio) for the others.
  - These times include the refit, so they lean conservative. TPE may also pick costlier settings over 30 trials than over 10 random ones, so read the estimate as ±30 %.
  - More workers would not help: 7 workers run each trial 1.8× slower, which gives the same throughput as 4.

| | L0 (top 5 + references) | L1 (purged) | Total |
|---|---|---|---|
| CPU-h by finalist, L0 | ET 8.3 · **RF 24.6** · HGB-mono 2.6 · XGB 3.5 · LGBM 1.35 | | |
| **As specified** (L1 = top 2: ET, RF) | 10.1 h | 8.2 h | **18.3 h** |

RF costs about two thirds of the total: 24.6 CPU-h at L0, and the same again at L1.

| Option | What changes | Total | Cost |
|---|---|---|---|
| **A (recommended)** | Nothing. Run L0 (≈ 10.1 h) and L1 (≈ 8.2 h) as **two separate standalone runs**, e.g. on two nights. Each is resumable and under 14 h | 18.3 h | Wall time only; no rule changes |
| B | L1 for the top 1 (ET) + reproduction only | 12.2 h | Amends R-49 again. The decisive F1 check (2) then covers only one F1 model and one algorithm family |
| C | L1 for ET + HGB-mono (the next non-RF finalist) instead of ET + RF | 12.8 h | Still two F1 models, from bagging and boosting. Changes the "top 2" rule to a cost-based choice, which must be disclosed |

I do not propose fewer seeds for RF (that breaks "better in all 5 seeds"), a smaller RF search space (that breaks the equal budget), or dropping RF (that overturns the R-50 outcome).

### Anything suspicious
- **The L0 margins are large:** 20–45 % better than the reproduction in every sector, for every F1 configuration. Phase 1 showed L0 rewards leakage, so I treat these margins as *not yet evidence*. See (2); L1 decides.
- **ET's identical re-screen score** was checked and explained above.

### Commands
```
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage rescreen   # done (resumable)
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage rank
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage tables
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage estimate
```

### Open questions for the reviewer
1. Finals schedule: option A, B or C?
2. Approve the top 5 as listed?
3. Approve the safety cap of 524 s?

### What I plan next (after approval)
- Start `--stage final` (L0) as a standalone process; then `--stage robust` (L1) according to the chosen option.
- Give the member the start, progress-check and resume commands.

---

## R-48 / R-49 carried out; Phase 4 screen running (2026-12-07)

R-48 and R-49 were committed in `b84cd74` before anything else was done.

### R-48: dataset version, outcome (a)
- The record lists **Version 1** (6 Sept 2026) and **Version 2** (14 Sept 2026). Their file lists were read through Mendeley Data's public API.
- The two versions have the same 31 files, with the same file IDs, download URLs and SHA-256. Both were downloaded to `data/external/mendeley_v{1,2}/`, which is gitignored and never committed.
  - Version 1's files were downloaded.
  - Version 2's files are local copies, because they are the same stored objects.
  - Every SHA-256 was verified [phase4_dataset_download_log].
- **Our copy is byte-identical to both versions** for all 31 files [phase4_dataset_manifest]. Row-level comparison of the files used in modelling (5 preprocessed, 5 merged, the events file): identical bytes, 0 rows added or removed, 0 changed values [phase4_dataset_rowdiff].
  - Our copy has one extra file, `inspecting.ipynb`, which is not in the record and not used by us.
- The "Version: 1.0" label sits inside the README, and that README is itself identical in both record versions, so it does not identify the version. Disclosed in REPORT §2.
- **The dataset version therefore cannot explain the R-22 gaps** (e.g. S3 MAE 5.231 vs 3.69). Those remain attributed to details the paper does not state.
- `data/README.md`:
  - **Contributors** are filled from the record's public metadata: Tommaso Adamo, Lucio Colizzi, Giovanni Dimauro, Emanuela Guerriero, Nunzia Lomonte, with affiliations. The record's own README still has the placeholder, so the source is stated.
  - **"How to cite" stays TODO.** Neither the README (a placeholder) nor the metadata contains citation text, and I did not compose one.
- Commands: `python -m src.data.compare_versions --config configs/dataset_versions.yaml --step manifest | download | rows`.

### R-49: how the long stages now run (D-46)
- **Unit of work.** One task = one (configuration, sector, seed, outer fold), with the same folds, trials, caps and seeds as designed. The parent process appends each finished task to `data/interim/phase4/<level>/tasks.jsonl` (flush + fsync) and the fold's predictions to `pred/<key>.npz`.
- **Restart and safety.** A restart skips finished tasks. A lock file prevents two runs of the same stage. `progress.log` gets one line per task.
- **L1 scope.** `robust_top_k: 2`: L1 covers the top 2 finalists and the reproduction.
- **Tests.** Two new tests cover resuming (a truncated last line is ignored, finished tasks are not re-run) and the task list (1,700 screen tasks, unique keys). 30 tests pass.
- **Instructions for the member** are in README, "Running a long Phase 4 stage":
  - start: `.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage screen`
  - progress: `... --stage status --of screen`, or `Get-Content data\interim\phase4\screen\progress.log -Tail 5 -Wait`
  - resume: the same start command.

### Screen run log
- **21:08, first start.** Stopped after 9 s with 0 tasks done. The cause was a race: parallel workers built the same F1 feature cache, and one read a half-written file. Fixed in `2c18261`: the parent builds the caches before starting the workers, and writes them atomically. The two possibly-corrupt caches were deleted and rebuilt.
- **21:09, restart.** Started as a process detached from the Claude session (WMI `Win32_Process.Create`), with output in `data/interim/phase4/screen/stdout.log`.
- **Observed speed.** The slowest tasks run first (RF on F1, S4) and take about 300 s each, against the pilot's 130 s. This laptop has 4 physical cores (8 threads), so 7 parallel jobs give much less than the 5.25 effective cores the pilot assumed. **Corrected estimate (21:27, 28 of 1,700 tasks done in 17.8 min).** The first RF tasks run 1.9–2.3× slower per task than the pilot. Applying that factor to the pilot's 817 CPU-min, spread over 7 jobs, gives a screen of **about 3.7–4.5 h**, ending around 00:50–01:40 on 8 Dec, instead of 2.6 h. The trials and caps are unchanged (R-49). The same factor applied to the finals gives about 4.5–14 h for L0, so the finals need a fresh estimate at Checkpoint 4a. Free RAM during the RF tasks was about 1 GB of 15.8 GB.

---

## Phase 4 preparation: stopped before the long run (2026-12-07)

**Status.** The close-out notes are done. R-42 … R-47 and the Phase 4 design (D-39 … D-44) were committed in `5dc1d0f` before any Phase 4 code ran. The Phase 4 code, config, tests and a timing-only pilot are committed in the commit that adds this section. **No Phase 4 score has been computed**: no screening, no finals, nothing in `results.csv`. I stopped for two reasons, both required by your instructions:
1. the dataset version labels differ (R-41 note);
2. the run is far longer than 30 minutes (rule 9).

### 1. Dataset version (R-41 note): the labels differ

| | Our copy | Public record | Paper |
|---|---|---|---|
| Version | README says "Version: 1.0" | **Version 2** | not stated |
| Date | "publication date 07/08/2026", which is the paper's *received* date | published 14 Sept 2026 | — |
| DOI | placeholder | 10.17632/c837v6p8ph.2 | `10.17632/c837v6p8ph`, no version (data-availability statement, p. 16; dataset described in Sec. 4.1, pp. 7–8) |
| Rows per sector (10-min grid) | 33,259 | 33,259 | not stated |
| Irrigation/fertigation events | 789 | 789 | not stated |

- **Reading.** Our copy's *content* matches the V2 description (row and event counts), but its *label* says 1.0, and its date suggests the files were prepared for submission. The two may be the same data with an old README, or V2 may contain corrections our copy lacks. I cannot tell without the V2 files.
- **Why it matters.** If the paper's authors trained on an earlier V1 that differs from our files, this could explain part of the R-22 reproduction gaps (S3 MAE 5.231 vs 3.69; S2 0.765 vs 0.60).
- **Not downloaded.** Per your instruction, nothing was downloaded.

### 2. Time estimate (pilot, timing only)
- **How it was measured.** The pilot ran on the largest sector (S4, 12,676 rows). For each of the 66 configurations it timed one outer fold: 2 random trials over the 3 inner folds, plus 1 refit. It then scaled the result to all sectors (×3.71 rows) and 5 outer folds, and assumed 7 parallel jobs at 75 % efficiency.
- **Outputs.** `reports/tables/phase4_pilot_timing.csv` and `phase4_pilot_log.txt`. No score was printed or saved.

| Stage | Work | Wall time (estimate) |
|---|---|---|
| Screen (D-41) | 66 configs × 5 sectors, seed 42, 10 trials, cap 120 s | **≈ 2.6 h** |
| Final L0 | top 5 × 5 seeds × 5 sectors, 30 trials, cap 300 s | **≈ 2.5 h** (finalists of median cost) to **≈ 7.5 h** (the 5 slowest: RF, SVR) |
| Final L1 (R-46) | same, purged CV | about the same as L0 |
| **Total** | | **≈ 7.6 h to ≈ 17.7 h** |

- **Which end of the range is likely.** The finalists decide where the total lands. Tree ensembles and SVR on F1 cost the most: RF takes 27–29 s per trial on S4.
- **Uncertainty.** TPE may choose costlier settings than the random pilot trials, so treat the range as ±30 %.
- **Cheaper option.** Halving the caps (screen 60 s, final 150 s) gives ≈ 2.1 h + 2 × (2.5 h to 3.9 h), a total of ≈ 7 h to ≈ 10 h. The cost is that slow models get fewer trials than the 30 set in R-44, which would be disclosed. This changes the budget, so it needs your approval.

### What I need from you
1. **Dataset version:** run Phase 4 on our copy as it is, with the version mismatch disclosed in the Phase 4 report? Or may I download the V2 files from the Mendeley record (DOI 10.17632/c837v6p8ph.2) into a new folder and compare them file by file before running?
2. **Budget:** approve the long run (≈ 7.6 h to ≈ 17.7 h) as specified in D-41, or the cheaper caps?

### Commands
- Pilot: `python -m src.models.phase4 --config configs/phase4.yaml --stage pilot`.
- After approval: `--stage screen`, `--stage final`, `--stage robust`, `--stage tables`.

---

## Checkpoint 3 review fixes (R-35 … R-41), reporting only (2026-12-07)

No retraining and no new test evaluation. Every new number comes from `data/processed/phase3_test_predictions.csv` or from train + validation rows. R-35 … R-41 and the new definitions D-35 … D-38 were committed (`4a84e2d`) **before** the new numbers were computed.

### What I did
- **R-35:** the correction note under R-30 is kept. The reference label stays "trained on train + validation, A-22".
- **R-36:**
  - Added the Wilcoxon sentence to REPORT §5 and §6.3, and to DEFENSE_NOTES Q6.
  - Added the block counts (D-35) [phase3_bootstrap_blocks]. Independent 24-h windows in the in-season test: S1 10, S2 22, S3 30, S4 7, S5 9. Blocks drawn per resample, mean: 8.8 / 17.8 / 26.4 / 7.8 / 9.6.
- **R-37:** the three verdict sentences replace the old headline in REPORT §1 and §6.3, in this packet and in DEFENSE_NOTES. New defence Q7, "Your model beats Adamo only because persistence does?", is answered: yes; the contribution is the corrected evaluation.
- **R-38:** added the pooled-row weighting to `compare` (D-36). It uses the same block draws, and the original columns are unchanged (checked with `DataFrame.equals`). It is reported in REPORT §6.4 as a labelled sensitivity analysis.
  - The verdict is unchanged.
  - M2 and M3 move from "worse than persistence" to "not distinguishable".
  - M4's gain over R0 loses significance.
- **R-39:** `src/evaluation/water_check_refit.py` (D-37) checks the saved Phase 3 models. It reads train / gap / validation rows only; a new test, `test_refit_water_check_reads_no_test_rows`, enforces this.
  - The only status change is **M2 in S3, fail → pass** (rise 0.751). M2 still fails in S1 (0.160) and S4.
  - **No pair is flagged "implausible."** For M6 in S5 the response is 0.083 per L (window) and 0.336 per L (last-hour pulse), below the largest measured bounds of 0.199 and 0.530. Both bounds are S3's.
  - The cause of M6's S5 response is **"unexplained"**. The training-row slope is 0.018 per weighted litre, against a = 0.412 [phase3_m6_s5_cause].
  - Model cards now show the Phase 2 and post-refit results side by side, with a per-sector summary.
- **R-40:** KPI table (D-38) [phase3_kpi]. In season, neither the winner nor persistence meets RMSE < 3 % VWC; REPORT §6.5 and the model cards say so.
- **R-41:**
  - Wrote `data/README.md`: title, licence link, Open-Meteo/ERA5 credit, and the list of our changes.
  - **Authors and DOI are not stated in our copy** (placeholders), so the file says so instead of inventing them.
  - Corrected R-34 and README.md: **our copy of the dataset has no `LICENSE.txt`** (nor `CITATION.cff` or `file_manifest.csv`), although its README lists them. The licence comes from the README text only.
  - Tagged the final commit `v1.0-adamo-comparison`; REPORT.md cites the tag at the top.

### Git history check (R-41)
- `git log --all -- p2irre.pdf`: **empty**. The paper was never committed; it is in `.gitignore`.
- No PDF other than our own figures (`reports/figures/*.pdf`) has ever been in the history.
- The original dataset folder was never committed (0 history entries; `.gitignore`).
- Tracked files (`git ls-files`, before this commit: 297) fall into these groups:
  - our code, configs, tests and reports;
  - our models;
  - derived data in `data/processed` and `data/splits` (CC BY 4.0 derivatives, attributed in `data/README.md`).
- The reports quote numbers and short passages from the paper, with page references. No figure, table image or text block from the paper is copied.
- **No non-CC third-party file is tracked.**
- The remote `origin` exists; **nothing has been pushed**.

### Commands
```
.\.venv\Scripts\python.exe -m src.evaluation.phase3_analysis --config configs/phase3.yaml --stage analyse
.\.venv\Scripts\python.exe -m src.evaluation.water_check_refit --config configs/phase3.yaml
.\.venv\Scripts\python.exe -m src.models.model_cards --config configs/phase3.yaml
```
`python -m src.run_phase3` runs all of them; the test run itself is skipped by the guard. Tests: `python -m pytest tests`, 25 passed.

### New tables
- `phase3_bootstrap_blocks.csv`
- `phase3_kpi.csv`
- `phase3_water_check_refit.csv`
- `phase3_m6_s5_cause.csv`
- `phase3_level_by_split.csv` (Checkpoint 3)
- pooled-row columns in `phase3_comparisons.csv`

### Open questions for the reviewer
1. **R-39 flag vs expectation.** R-39 said the flag "applies to M6 in S5". Under the rule as written, M6 in S5 is **not** flagged, because the cap is the most responsive sector (S3, a soilless pot). Its 0.336 per L pulse response is about three times S5's own upper bound (0.113), and S5's lag 0–12 h effect is significantly negative. I applied the rule literally and reported this.
   - Should the flag instead compare with **the sector's own** upper bound? That would be a reporting change only.
2. **Dataset credit.** Before any public push, the author list and DOI must come from the published Mendeley Data record. Do you have them, or should the credit line cite the paper only?

### Plan
None. Waiting for "push approved" or further instructions.

---

## Checkpoint 3: final evaluation, one test run (2026-12-07)

Full write-up: **[reports/REPORT.md](REPORT.md)**, the thesis chapter with the 10 sections of R-33.
- Defense notes: [reports/DEFENSE_NOTES.md](DEFENSE_NOTES.md).
- Figure map: [reports/FIGURE_MAP.md](FIGURE_MAP.md).
- Model cards: `models/<name>-v1.0/model_card.md`.

Every test number comes from `data/processed/phase3_test_predictions.csv`, saved by the single run, through the tables `reports/tables/phase3_*`. `reports/test_log.csv` holds 152 rows: 12 `phase1_adamo` and 140 `phase3`.

### Verdict (R-29)
- **(a)** The winner (lasso-delta-F0, M1) is **better than the best Adamo model** (M4, "Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build") on the in-season test set:
  - MAE difference −2.234 % VWC, block-bootstrap 95 % CI [−2.611, −1.762];
  - Wilcoxon p = 0.188;
  - lower MAE in 4 of 5 sectors.
- **(b)** The winner is **not distinguishable from persistence**:
  - MAE difference +0.155 % VWC, 95 % CI [−0.230, +0.312];
  - Wilcoxon p = 0.625;
  - lower MAE in 1 of 5 sectors.
- **Verdict (R-37 wording):** Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

### What I did
- **Recorded R-30 … R-34** in DECISIONS.md and CLAUDE.md.
- **Wrote the Phase 3 rules D-30 … D-33 and committed them before any Phase 3 code ran on test** (`c1afa05`).
- **Wrote the Phase 3 code with a `--rehearsal` mode.** The rehearsal runs the identical code train → validation, logs nothing and saves no models. It reproduced all 30 Phase 2 validation MAE cells exactly.
- **The rehearsal exposed one flaw in D-31, fixed before the test as D-34** (`657adc2`):
  - 144-row bootstrap blocks covered the whole S1–S3 evaluation sets, so those sectors added no variance to the CI.
  - Blocks are now 24-h time windows.
- **The rehearsal also found an analysis bug**, fixed before the test: the confusion matrix used class names where the data hold integer codes.
- **Ran the single test run** (`454ef8a`, 48 s):
  - six models (M1–M6) retrained on train + validation with frozen hyperparameters and the A-22 rule (24-h gap);
  - M3 and M4 over seeds 42–46;
  - predictions, permutation importance, SHAP, the Fig. 6 sensitivity and the model files all saved in that run.
- **Computed every metric, CI, test and figure afterwards from the saved files.** No re-prediction.
  - Re-running `phase3_analysis --stage analyse` reproduces every table byte for byte (checked with md5 after adding the level table below).
- **Model cards** for all 6 models (`src/models/model_cards.py`):
  - The lasso-Δ card says plainly that in S3–S5 the model is persistence plus a constant drift (+0.934 / +0.080 / −0.093), and that deciding irrigation amounts is out of scope because its water weight is zero.
  - Every card gives the water-check status per sector: pass / fail / borderline / cannot be checked.
- **Wrote the reports:**
  - FIGURE_MAP.md (Table 3, Fig. 5, Fig. 6 and Fig. 7 mapped to our files);
  - REPORT.md;
  - DEFENSE_NOTES.md (the 5 required questions plus 7 more);
  - README rows for Phase 3 and the data licence.
- **Added `level_by_split`** to the analysis (`tables/phase3_level_by_split.csv`): the mean moisture per split, read from data only.
  - It explains the S2 over-prediction: mean moisture is 49.45 in training and 39.51 in test.
  - It explains the S3 level-model failure: 84.72 in training, 59.29 in validation, 87.92 in test.
- **Tests:** `pytest tests`, 23 passed (results below).

### Commands
```
.\.venv\Scripts\python.exe -m src.run_phase3 --config configs/phase3.yaml
```
- This skips the test run, because it is already logged and the guard refuses a second one.
- It then regenerates every table, figure and model card from the saved files.
- The individual steps are:
  - `python -m src.models.phase3 [--rehearsal]`
  - `python -m src.evaluation.phase3_analysis --stage analyse|learning [--rehearsal]`
  - `python -m src.models.model_cards`

### Key tables
In-season test MAE (% VWC) [phase3_results]:

| Model | S1 | S2 | S3 | S4 | S5 | Mean (primary) | Pooled-sample MAE |
|---|---|---|---|---|---|---|---|
| M1 lasso-delta-F0 (winner, best MILP) | 7.054 | 5.690 | 2.776 | 2.881 | 2.159 | 4.112 | 3.052 |
| M2 lasso-delta-F2 (best deployable) | 7.249 | 6.277 | 3.685 | 2.881 | 2.159 | 4.450 | 3.148 |
| M3 lgbm-mono-delta-F0 (best decision-usable) | 6.568 | 7.325 | 2.994 | 2.559 | 2.245 | 4.338 | 3.011 |
| M4 adamo-type-xgb-timing (best Adamo) | 6.800 | 7.753 | 11.618 | 3.155 | 2.403 | 6.346 | 3.845 |
| M5 persistence | 8.720 | 3.308 | 2.776 | 2.845 | 2.140 | 3.958 | 3.045 |
| M6 hybrid-v2 (reported, no role) | 6.571 | 6.729 | 2.961 | 2.702 | 2.136 | 4.220 | 2.994 |
| R0 Adamo reproduction (Phase 1 test) | 7.761 | 8.414 | 12.925 | 3.005 | 2.372 | 6.895 | 3.955 |

Comparisons on the in-season test set (difference x − y; 95 % CI) [phase3_comparisons]:

| Comparison | MAE difference | 95 % CI | Result |
|---|---|---|---|
| M1 − M4 (R-29 a) | −2.234 | [−2.611, −1.762] | better |
| M1 − M5 (R-29 b) | +0.155 | [−0.230, +0.312] | not distinguishable |
| M1 − R0 (reference) | −2.783 | [−3.231, −2.210] | better |
| M2 − M5 | +0.493 | [+0.023, +0.629] | worse |
| M3 − M5 | +0.381 | [+0.023, +0.566] | worse |
| M4 − M5 | +2.388 | [+1.679, +2.772] | worse |
| M6 − M5 | +0.262 | [−0.182, +0.459] | not distinguishable |
| M4 − R0 | −0.549 | [−0.759, −0.282] | better |

Dry-down test (robustness only): persistence has a mean MAE of 1.112 and **every model is worse than it**. M1: 9.219; M4: 26.065.

Indicative comparison with Table 3 (p. 11), MAE S1–S5:

| Source | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Paper | 1.71 | 0.60 | 3.69 | 2.07 | 2.08 |
| M1 | 7.054 | 5.690 | 2.776 | 2.881 | 2.159 |

The full table, with R², F1-macro and Accuracy, is in `phase3_results.md`.

### New figures (`reports/figures/`, PNG 300 dpi + PDF)
- `phase3_pred_vs_actual`
- `phase3_timeseries` (lines broken at gaps > 3 h)
- `phase3_residuals`
- `phase3_mae_per_sector`
- `phase3_comparison_ci` (bars with bootstrap error bars)
- `phase3_confusion`
- `phase3_class_distribution` (paper Fig. 5)
- `phase3_sensitivity` (Fig. 6)
- `phase3_shap` (Fig. 7)
- `phase3_permutation_importance`
- `phase3_learning_curve` (validation)

### Deviations and new assumptions since Checkpoint 2.5
- **D-34** (before the test): bootstrap blocks are 24-h time windows instead of 144 rows. Reason above.
- **Correction to R-30.** R-30 says the reproduction's test numbers come from a model "trained on the training split only". In fact the Phase 1 test model was trained on **train + validation** (A-22, `ladder.run_test`), the same rows as the Phase 3 models.
  - It differs only in being the fixed Phase 1 run: paper-default hyperparameters, seed 42.
  - The reference comparison is labelled accordingly, and a correction note sits under R-30 in DECISIONS.md.
  - **Please confirm this label.**
- **D-32 borderline status.** Only one case is borderline: R0 in S1 (rise 0.495 against a threshold of 0.5), shown as "borderline (fail)". Roles are unaffected; they are frozen.

### Suspicious or noteworthy
- **The ranking depends on sector weighting.** On the pooled-sample MAE (dominated by S4 and S5, 1,927 of 2,367 rows), M6 (2.994) and M3 (3.011) are ahead of persistence (3.045) and M1 (3.052). The primary metric (unweighted sector mean, R-13) was fixed before the runs, so the verdict stands. The report states this.
- **M1 and persistence tie exactly in S3** (2.776119). This is genuine: moisture readings are integers, M1 is persistence + 0.934 there, and the signed errors split 67 / 67 around that shift.
- **M6's S5 sensitivity is implausible.** A 60-min pulse in the last hour gives +8.07 % VWC, although no water effect is detectable in S5. It is reported in REPORT §7.
- **M2's water weight changed after the refit.** On train + validation, M2 has a positive water weight in S3 (+1.559, standardised) and S1 (+0.234). Its water-check status on the card is the Phase 2 check (training-split fit, D-32), which fails. I did not re-check it on the refit, because that would need predictions on new inputs beyond what the single run saved.
- **No test result looks too good.** The best model is no better than persistence.

### R-34 (licence)
- The dataset README and `LICENSE.txt` state CC BY 4.0, which allows redistribution of derived files with attribution. Attribution has been added to README.md.
- The dataset README's contributor and DOI fields are placeholders, so the citation uses the paper.
- A git remote exists (`origin`). **Nothing has been pushed.**

### Open questions for the reviewer
1. Confirm the corrected R0 label (R-30 correction above).
2. Is the M2 water-check status fine as it is (the Phase 2 check), or should the Phase 3 refit be checked too? That check would be validation-period only and would not use the test set.
3. Before any push: may `data/processed` (derived from CC BY 4.0 data) go to the public remote with the attribution as written?

### Plan
Nothing further is planned without instructions. The test set has been used once, so no model will be changed or re-evaluated on it.

---

## Checkpoint 2.5: bounded Stage C, fourth role, Phase 3 list, validation only (2026-12-07)

Full write-up: **[reports/PHASE2_REPORT.md](PHASE2_REPORT.md) §8–13**. Numbers come from `reports/tables/phase2_stageC`, `phase2_water_lags`, `phase2_water_check`, `phase2_comparison_ABC` and `phase2_phase3_list`. These are generated from `reports/results.csv` (210 new rows, level `P2-C`). **The test set was not touched.** `test_log.csv` still holds only the 12 Phase-1 rows.

### What I did
- **Recorded R-24 … R-29** in DECISIONS.md and updated CLAUDE.md (rule 13 → R-29, Stage C, the fourth role, Checkpoint 2.5, the Phase 3 guard, the R-29 verdict format).
- **Wrote the full Stage C design** as D-22 … D-28 and A-23 … A-25, then **committed it before any Stage C code or run** (`b30ffcd`). The code followed in `8253f2e`.
- **C1 water timing:**
  - Built `water_vol_0_12h`, `water_vol_12_24h` and hourly `wh_00 … wh_23` from the same grid litres as `water_vol_to_24h`. Tests check that they sum to it exactly and use bins t+1 … t+144 only.
  - Ran lasso-Δ (F0_wt, F1_wt), XGBoost-Δ with monotone constraints on both windows (F0_wt, F1_wt), the Adamo-type XGBoost (F0_wt) and `hybrid_wt`.
- **C2 hybrid v2:**
  - Estimated the measured response per litre by lag from training-period episodes and fitted an exponential decay (figure `phase2_response_curve.png`).
  - effective_water = Σ_k wh_k·exp(−(23.5 − k)/T). `a` ∈ [0, 1] was tuned with g by Optuna on the inner training folds. No hand-set scale.
- **C3:** `mlp_ts` = the MLP with a StandardScaler on the target. The old MLP rows are logged as bug **B-01** in the new `reports/BUG_LOG.md`, labelled "superseded (bug B-01)" and kept out of ranking.
- **C4:** XGBoost-Δ on F1, 50 trials.
- **Run time:** Stage C took 6.4 min for 50 tasks (estimated 8–12 min). The water check took 1.5 min.
- **R-25 water check** run on all 59 configurations (A + B + C). Then the D-28 replacement rule was applied mechanically.

### Commands
```
.\.venv\Scripts\python.exe -m src.features.water_timing --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m src.evaluation.water_effect --config configs/phase2.yaml --stage lags
.\.venv\Scripts\python.exe -m src.models.phase2 --config configs/phase2.yaml --stage C
.\.venv\Scripts\python.exe -m src.evaluation.water_check --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m src.models.phase2_final --config configs/phase2.yaml
```
`python -m src.run_phase2` now runs Phase 2 and Stage C end to end (cached). Tests: `python -m pytest tests`, 21 passed.

### Stage C results [phase2_stageC]

| Configuration | Score | Sectors > 0 | Change vs counterpart | Water check |
|---|---|---|---|---|
| lasso Δ F0_wt (C1) | 0.037 | 2 | 0.000 vs lasso Δ F0 | fail |
| lasso Δ F1_wt (C1) | 0.029 | 2 | −0.006 vs lasso Δ F1 | fail |
| xgb_mono Δ F0_wt (C1) | −0.002 | 3 | +0.044 vs xgb_mono Δ F0 | fail |
| xgb Δ F1 (C4, added after Checkpoint 2 review) | −0.025 | 3 | +0.011 vs xgb Δ F0 | fail |
| xgb_mono Δ F1_wt (C1) | −0.048 | 3 | −0.002 vs xgb_mono Δ F0 | fail |
| hybrid_v2 Δ F0_h (C2) | −0.059 | 3 | +0.522 vs hybrid v1 | pass |
| xgb_mono level F0_wt (C1, best Adamo with timing) | −0.228 | 2 | +0.042 vs xgb_mono level F0 | fail |
| mlp_ts level F0 (C3) | −0.362 | 0 | +2.260 vs MLP B-01 | pass |
| mlp_ts Δ F0 (C3) | −0.396 | 0 | −0.209 vs MLP B-01 | fail |
| hybrid_wt Δ F0_wt (C1) | −0.551 | 2 | +0.029 vs hybrid v1 | pass |

### Measured response by lag [phase2_water_lags]
- Water in the **second half** of the 24-h window (lag 0–12 h to the target) has a significant positive effect in S1–S4.
- Water in the **first half** (lag 12–24 h) has no significant effect in any sector. `water_vol_0_12h` is therefore "cannot be checked" everywhere.
- S5 shows no positive effect at any lag.

### Roles after the replacement rule (R-24, R-25; D-28, D-29) [phase2_phase3_list]

| Role | Selected | Score | Decision |
|---|---|---|---|
| Overall winner | lasso Δ F0, per sector | 0.037 | kept (Stage C best +0.000) |
| Best MILP-embeddable | lasso Δ F0, per sector | 0.037 | kept |
| Best deployable | lasso Δ F2, per sector | 0.004 | kept (no Stage C qualifier) |
| **Best decision-usable** | **lgbm_mono Δ F0, per sector** | −0.051 | kept against hybrid_v2 (−0.059). **Not better than persistence** |
| Best Adamo | **xgb_mono level F0_wt** (Adamo-type XGBoost with water timing) | −0.228 | **replaced** (+0.042 ≥ 0.01) |

**Phase 3 list (R-28):**
1. lasso Δ F0
2. lasso Δ F2
3. lgbm_mono Δ F0
4. xgb_mono level F0_wt
5. persistence

Each is evaluated once in-season and once on the dry-down test. The Adamo reproduction reuses its Phase 1 test numbers.

### R-26 fairness note
- **L0 target (paper's), in-season R²:**
  - persistence: −3.008 / −0.687 / −1.317 / −0.572 / −1.365;
  - Adamo: 0.111 / 0.501 / 0.575 / 0.480 / 0.548.
  - So Adamo has real skill on the paper's target and loses to persistence only on the true 24-h point target.
- **L3 (Track M, validation) in-season R²:**
  - persistence: −0.421 / −0.711 / 0.413 / 0.353 / 0.514;
  - Adamo reproduction: 0.137 / −1.166 / −0.141 / 0.269 / 0.587.

Sources: results.csv, L0 `cv_oof_pooled` / L3 `val`, `in_season`.

### R-27 confirmations
1. **Input standardisation.** Every linear, ridge, lasso, polynomial-ridge, SVR, kNN, MLP / mlp_ts and hybrid-ridge model is built through `_scaled` in `src/models/zoo.py`: median `SimpleImputer` → `StandardScaler` → estimator. The polynomial model has a second scaler after the expansion.
   - The pipeline is fitted inside `Candidate.fit`, which only ever receives training rows: inner-fold training rows during tuning (`phase2.tune`), the training split at refit (`phase2.run_task`).
   - Validation rows are only transformed.
   - The past-only carry-forward (D-19) is not fitted; it uses earlier rows only.
   - `mlp_ts` also standardises its target on the same training rows.
2. **S3 was not left out of the selection score.** Its training split has 267 rows, 51 distinct days and 42 events seen by the rows (50 events start inside its time window), well above the 7-day rule [phase2_low_data_check]. All five sectors are tuned and scored.

### Deviations and new assumptions since Checkpoint 2
- **A-23:** the lag-window baseline is the pre-episode level, not the 6-h trend.
- **A-24:** one exponential response shape; the pooled shape is used for S2 and S5.
- **A-25:** "significantly > 0" = bootstrap CI lower bound > 0.
- **hybrid_wt** is the C1 hybrid, with its two coefficients fixed from the training lag-window effects (the v1 logic). Hybrid v2 is the separate C2 model.

### Anything suspicious
- **The winner did not change, and lasso Δ F0_wt is identical to lasso Δ F0.** The penalty zeroes the water windows exactly as it zeroed the 24-h total. Nothing about this is too good; it confirms that the lasso is persistence plus drift and mean reversion.
- **mlp_ts Δ got worse after the fix** (−0.396 vs −0.187). Same search space and budget; I report it as is.
- **Adamo reproduction:** fails the water check in S1 by 0.01 % VWC (PDP rise 0.49 against the 0.5 threshold).
- **lgbm_mono and hgb_mono pass with the 24-h total.** Their monotone constraint forces a non-negative slope, while §8 shows timing matters. Passing is therefore necessary, not sufficient (PHASE2_REPORT §10).

### Possible causes of S5's missing water effect (R-25)
1. **Low flow rate:** 0.4 L/min, median episode 6.4 L, below the probe's resolution.
2. **Probe placement:** possibly outside the wetted bulb or deeper than a short episode wets (not stated in the paper).
3. **Faulty-reading rows:** sawtooth and below-floor readings may leave residual drift.
4. **Daily cycle:** S5's daily moisture swing is larger than the expected rise.

### Open questions for the reviewer
- **Q1.** The best-Adamo role moved to `xgb_mono | level | F0_wt` under the replacement rule. That is the paper's model with our water-timing inputs. Should Phase 3 condition (3), "comparison with the paper's value", still refer to the reproduction (Phase 1 test numbers)? My plan is yes.
- **Q2.** The decision-usable model, lgbm_mono Δ, uses the 24-h total. Hybrid v2 uses the timing and passes in 4 sectors instead of 3, but scores 0.009 lower, so the rule keeps lgbm_mono. I will keep it unless you say otherwise.
- **Q3.** The Phase 3 guard: I plan a single tag `phase3_final` that allows exactly one run. That run evaluates all five Phase 3 models on both test sets and writes everything to test_log.csv in one call; any later call is refused.

### What I plan next (after approval)
Phase 3, exactly once:
1. Retrain the five listed models on train + validation.
2. Evaluate each in-season and on the dry-down test.
3. Write the R-29 two-sentence verdicts (block-bootstrap CI, Wilcoxon, sectors won), the figures, the model cards, REPORT.md and DEFENSE_NOTES.md.

---

## Checkpoint 2: algorithm comparison on Track M, validation only (2026-12-07)

Full write-up: **[reports/PHASE2_REPORT.md](PHASE2_REPORT.md)**. Every number below is copied from `reports/tables/phase2_*`, which are generated from `reports/results.csv` (535 rows `P2-A`, 80 rows `P2-B`). **The test set was not touched:** `test_log.csv` still holds only the 12 Phase-1 Adamo rows.

### Answers to R-23
- **Monotone constraint: specified by the paper, not added by us.**
  - p. 10, §4.4.1: "Crucially, for the XGBoost model, we enforced monotonic constraints on `water_vol_to_T̄`, the empirical proxy of the decidable variable w_s. This ensures that increasing w_s strictly non-decreases the predicted soil moisture."
  - So no new assumption is needed, and the reproduction keeps it.
  - The unconstrained XGBoost is already reported as a diagnostic in the Phase-1 water PDP (`phase1_water_pdp.*`).
- **Second test run: a deliberate guard check, not a retry.**
  - The single command that ran the test (`... --stage test > data/interim/test_log_run.txt`) was followed, in the same shell line, by a second call labelled `--- guard check (must refuse):`. Its only purpose was to prove that the guard refuses.
  - The guard is the first statement of `run_test`, before any data is read. The call exited with "Refusing: a 'phase1_adamo' test evaluation is already in …test_log.csv".
  - `test_log.csv`: **12 rows, all `phase_tag = phase1_adamo`, `model = adamo_xgb`, one timestamp (2026-12-07T15:23:23)**. 6 rows are in-season test (5 sectors + all) and 6 are dry-down.
  - In future I will test the guard on a temporary copy of the log rather than the real one.
- **Persistence's in-season R², next to Adamo's** [phase1_r2_season], now also in PHASE1_REPORT §5:

| Level | Model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| L0 (published target) | Adamo | 0.111 | 0.501 | 0.575 | 0.480 | 0.548 |
| L0 | persistence | −3.008 | −0.687 | −1.317 | −0.572 | −1.365 |
| L2 (true 24-h target) | Adamo | −0.147 | 0.073 | 0.695 | 0.340 | 0.562 |
| L2 | persistence | −0.543 | −0.292 | 0.717 | 0.234 | 0.438 |

  At L2, persistence still wins on MAE while Adamo has the higher in-season R² in S1, S2, S4 and S5: persistence is exact on the many unchanged rows, while Adamo makes fewer large errors.
- **R-22 done.** `phase1_reproduction.md` now compares each Table-3 value with the mean ± std of the 5 seed-level CV means (fold-averaged), and the result is called an *approximate reproduction*.
  - Gaps above 10 %: MAE in S1 (−30.3 %), S2 (+27.4 %), S3 (+41.8 %) and S4 (−14.8 %); R² in S3 (−21.6 %); F1 in S3 (−11.6 %) and S4 (−21.1 %).
  - Secondary note: 19 of 20 paper values lie inside our fold range.

### What was done
- Recorded R-12 … R-23 in DECISIONS.md and updated CLAUDE.md: rule 13, the R-16 / R-19 / R-21 candidates, the R-13 / R-14 / R-15 / R-17 tuning and selection rules, R-20 / R-12, and the R-18 verdict rule.
- **Fixed every Phase-2 rule before any Phase-2 result:**
  - D-14: metric and selection;
  - D-15: inner CV;
  - D-16: water-effect windows, chosen from the event-response figure before computing;
  - D-17: water-response column and flag;
  - D-18: hybrid;
  - D-19: missing values;
  - D-20: F1 / F2 engineered features.
  
  The conservative fixed hyperparameters (R-14) were written in `configs/phase2.yaml` before the low-data check.
- **R-14 low-data check:** every sector has at least 51 distinct training days (S3: 51), so all are tuned and all count in the score.
- **R-20:** event-aligned response figure and the per-sector water-effect estimate with bootstrap CI.
- **Stage A** (33 configurations × 5 sectors + persistence + Adamo; 20 trials). The pilot estimated 7.8 min; it ran in 9.6 min.
- **Stage B** (top 4 × {F1, F2, F2+EC} per sector + pooled F1; 50 trials). Estimated 12–15 min; it ran in 4.9 min.
- Water response of the finalists, the three selections (D-21), and the coefficient inspection of the linear winners.
- **Tests: 17 pass.** The new tests check that the engineered features use no future values, that the inner folds keep the 24-h gap, and that Phase 2 never loads test rows.

### Commands to reproduce
```powershell
.\.venv\Scripts\python.exe -m src.run_phase2 --config configs/phase2.yaml   # all of Phase 2 (~15 min; cached tasks resume)
.\.venv\Scripts\python.exe -m src.models.phase2 --config configs/phase2.yaml --stage tables   # rebuild tables from the cache/logs
.\.venv\Scripts\python.exe -m src.evaluation.inspect_linear --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m pytest tests
```

### Key tables

**R-20 water effect** (train + validation episodes; % VWC per litre, median and bootstrap 95 % CI) [phase2_water_effect]:

| Sector | Median effect | 95 % CI | Episodes used |
|---|---|---|---|
| S1 | 0.080 | [0.029, 0.276] | 27 |
| S2 | 0.058 | [−0.012, 0.342] | 22 |
| S3 | 0.223 | [0.119, 0.530] | 19 |
| S4 | 0.070 | [0.023, 0.160] | 69 |
| S5 | −0.008 | [−0.205, 0.113] | 49 |

Training-period values, used for the hybrid's a: 0.079, 0.091, 0.179, 0.097 and −0.045 (clipped to 0).

**Comparison, top of the table** [phase2_comparison]. Validation MAE in % VWC. Score = mean skill vs persistence (R-13):

| Rank | Configuration | Score | Sectors > 0 | MAE S1 / S2 / S3 / S4 / S5 | MILP | Deployable | Water response |
|---|---|---|---|---|---|---|---|
| 1 | lasso, Δ, F0, per-sector | **0.037** | 2 | 7.294 / 4.821 / 9.294 / 1.722 / 2.168 | yes | no | flat in S1–S5 |
| 2 | lasso, Δ, F1, per-sector | 0.035 | 2 | 7.305 / 4.819 / 9.379 / 1.722 / 2.168 | yes | no | flat in S1–S5 |
| 3 | lasso, Δ, F1, pooled | 0.024 | 4 | 7.341 / 5.105 / 11.032 / 1.586 / 1.947 | yes | no | flat in S1–S5 |
| 4 | ridge, Δ, F0, per-sector | 0.008 | 3 | 7.696 / 5.370 / 9.691 / 1.784 / 1.986 | yes | no | flat in S1–S5 |
| 5 | lasso, Δ, F2, per-sector | 0.004 | 1 | 7.379 / 5.634 / 9.353 / 1.722 / 2.168 | yes | **yes** | flat in S1–S5 |
| 6 | lasso, Δ, F2+EC, per-sector | 0.001 | 1 | 7.374 / 5.729 / 9.353 / 1.722 / 2.168 | yes | with EC probe | flat in S1–S5 |
| 7 | persistence | 0 | 0 | 7.803 / 5.583 / 9.240 / 1.715 / 2.151 | yes | yes | flat (by construction) |
| 8 | kNN, Δ, F2+EC, per-sector | −0.000 | 4 | 7.289 / 5.334 / 9.055 / 1.620 / 2.551 | no | with EC probe | flat in S1–S5 |
| 12 | XGBoost, Δ, F0 (best tree) | −0.037 | 2 | 7.049 / 6.272 / 10.599 / 1.799 / 2.067 | yes | no | not checked (not a finalist) |
| 43 | XGBoost monotone, level, F0 tuned = **best Adamo (R-18)** | −0.270 | 2 | 7.212 / 6.634 / 15.738 / 2.652 / 2.122 | yes | no | flat in S1, S5 |
| 47 | Adamo reproduction | −0.290 | 1 | 7.014 / 7.416 / 15.850 / 2.282 / 2.536 | yes | no | flat in S1, S3, S5 |

The full table has 51 configurations; it also gives RMSE, R², F1, Accuracy, max error, bias, fit time and inference time per sample.

**Three selections (D-21):**

| Role | Configuration |
|---|---|
| Overall winner | lasso, Δ, F0, per-sector |
| Best MILP-embeddable | the same model (runner-up: lasso, Δ, F1) |
| Best deployable | lasso, Δ, F2, per-sector |

**All three are "not usable for irrigation decisions"**: their coefficient on planned water is 0 [phase2_linear_coefficients]. In S3, S4 and S5 the winner is persistence plus a constant drift: every lasso coefficient is 0 at α = 5.67.

### New figures
- `phase2_event_response_explore.png/.pdf`: event-aligned moisture response, training period (basis of D-16).
- `phase2_stageA_score_bar`, `phase2_score_bar` (.png/.pdf): selection score with seed error bars, coloured by MILP-embeddability. The MLP-level bar is clipped at −0.7 and labelled with its value.
- `phase2_stageA_heatmap`, `phase2_heatmap` (.png/.pdf): validation MAE (numbers) and skill vs persistence (diverging colour), configuration × sector.

### Deviations and new assumptions since Checkpoint 1
- D-14 … D-21 (above).
- F2 now includes the engineered past-only features, all node-measurable (D-20). The Phase-1 F2 had none.
- The hybrid follows R-21 literally: a is the immediate per-litre rise, fixed and not tuned (D-18).

### What looks suspicious (and what was checked)
1. **The winner is barely better than persistence (+3.7 % mean skill, positive in only 2 sectors) and has no water response.**
   - Checked: the coefficients show the lasso keeps only `soil_moisture`, a few weather terms and the intercept; there is no bug.
   - Persistence's validation MAE equals the Phase-1 L3 values (7.803 / 5.583 / 9.240 / 1.715 / 2.151), so the pipelines agree.
2. **Linear-level and linear-Δ give identical results.** This is expected: OLS with y(t) as an input absorbs the Δ shift. It is a check that the Δ wrapper is correct.
3. **MLP-level diverged in S1 (MAE 84.3).** The pipeline does not standardise the target (Q4).
4. **The hybrid is worse than persistence in S1 and S2** (11.2 and 16.8 vs 7.8 and 5.6). a·W uses the immediate per-episode rise over a whole day's volume, so it overshoots. This was predicted in D-18 before the run.
5. **Every water response is flat or small.** The two Adamo versions respond the most, and they are the least accurate tree models.

### Open questions for the reviewer
- **Q1. Phase 3 with water-flat models?** Under the rules, the three selections are all "not usable for irrigation decisions".
  - Options:
    - (a) take them to Phase 3 as selected, and report the flag;
    - (b) also carry to Phase 3 the best MILP-embeddable model with a non-flat response in most sectors (`xgb_mono | level | F0` = best Adamo, flagged only in S1 and S5), so the thesis has a decision-usable model, even though it is worse than persistence on MAE;
    - (c) first run Q2.
  - We recommend **(c), then (a) + (b)**.
- **Q2. Split the decision variable by timing.** `water_vol_to_24h` totals the planned water over 24 h, but the event curves show the effect fading within about 12 h.
  - Proposal: replace it by planned litres in (τ, τ + 12 h] and (τ + 12 h, τ + 24 h]. Both are still the planned decision (R-09), both still enter the MILP linearly, and the monotone constraint can apply to each.
  - Run as a labelled Stage C on the top configurations plus monotone trees, same budget.
  - This changes the input definition, so we need your approval.
- **Q3. Hybrid a.** Keep the literal R-21 design, which fails, or allow a = λ × event estimate with λ ∈ [0, 1] tuned in the inner CV (still a ≥ 0 and physically signed)?
- **Q4. MLP target scaling.** Re-run the MLP rows with a standardised target (TransformedTargetRegressor), labelled as a re-run, with both rows kept? It does not change the Stage-B finalists: MLP-Δ scored −0.187 and MLP-level −2.622.
- **Q5. Trees in Stage B.** The F0 screen sent no tree ensemble to Stage B, so trees never saw the moisture-history features (F1). Add the best MILP tree (XGBoost-Δ, −0.037) as a fifth Stage-B finalist, or keep R-17 as is?

### Plan for Phase 3 (after your answers)
1. Retrain the selected models (and any added by Q1 / Q2) on train + validation, and evaluate each **once** on the in-season test, logged to test_log.csv. Persistence, the Adamo reproduction and the R-18 best Adamo are evaluated alongside.
2. Apply the R-18 verdict rule:
   - beat both persistence and best Adamo on test MAE;
   - moving-block bootstrap CI of the per-sample error difference;
   - Wilcoxon test over sectors;
   - comparison with the paper (indicative);
   - number of sectors won.
3. Dry-down test once as a robustness check for the final models, persistence and Adamo (R-15). Pooled models are labelled "not leak-free" (R-12).
4. All Phase-3 figures, model cards, REPORT.md and DEFENSE_NOTES.md.

---


## Checkpoint 1: Adamo reproduced; ladder L0–L3; one test evaluation (2026-12-07)

Full write-up: **[reports/PHASE1_REPORT.md](PHASE1_REPORT.md)**. Every number below is copied from `reports/tables/phase1_*` (generated from `reports/results.csv` and `reports/test_log.csv`).

> **R-08: Adamo's f_s is a regressor** (p. 8, Sec. 4.3: "training f_s as a regressor rather than a classifier is a structural requirement of the EDML paradigm"). MAE and R² are computed on its continuous output. F1-macro and Accuracy are computed after mapping the prediction and the target to the five Table-2 classes. **Primary metric = MAE (% VWC) on Track M** (D-07).

### What was done
- Recorded R-01 … R-11 in DECISIONS.md and updated CLAUDE.md (option-C split, two tracks, rule 13).
- **Track M build** (`src/data/build_trackm.py`, `src/data/faults.py`, `src/features/trackm.py`):
  - true clock-time 24-h target, with nothing imputed;
  - one fault rule for all sectors (R-04, A-19);
  - pH/EC error codes set to missing;
  - S5 water at 0.4 L/min;
  - ERA5 weather lagged 1 h;
  - built from the merged layer, which gives the most valid pairs (32,713 vs 30,786).
- **Option-C split locked** (`src/data/split.py` → `data/splits/`). The 24-h gaps, the ≥ 3-event check and the pooled-exclusion flags are all saved. S3 needed 50/25/25.
- **Ladder L0–L3** for Adamo (per-sector XGBoost, defaults, monotone +1 on water) and persistence (`src/models/ladder.py`):
  - 5 fold seeds at L0–L2;
  - 975 rows appended to `reports/results.csv`.
- **The one allowed test evaluation of Adamo:** in-season test and dry-down test, 12 rows in `reports/test_log.csv`. A guard in code refuses a second run (D-12), and it did.
- Checked the R-06 EC question, built the input-availability table, and defined F2 / F2+EC.
- Water-response PDPs per sector (R-09) and an F1-definition diagnostic.
- 13 pytest tests:
  - the target builder;
  - the split: order, 24-h gaps, no training or validation target inside the next split, pooled exclusion, purging;
  - no future values in features, except the decision variable.
- New assumptions A-12 … A-22; decisions D-07 … D-13. Status of A-01 … A-11 updated.
- No new package was installed.

### Commands to reproduce
```powershell
.\.venv\Scripts\python.exe -m src.run_phase1 --config configs/phase1.yaml        # Track M, split, ladder, F1 diagnostic (~3 min)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage test    # ran once; now refuses (rule 2)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage tables  # rebuild tables from the logs
.\.venv\Scripts\python.exe -m pytest tests
```

### Key tables

**Reproduction of Table 3 at L0** [phase1_reproduction]. Values are ours (paper Table 3, p. 11), mean over 5 seeds:

| Sector | MAE | R² | F1-macro | Accuracy |
|---|---|---|---|---|
| 1 | 1.195 (1.71) | 0.958 (0.89) | 0.918 (0.97) | 0.925 (0.95) |
| 2 | 0.752 (0.60) | 0.970 (0.99) | 0.910 (0.97) | 0.944 (0.96) |
| 3 | 5.225 (3.69) | 0.575 (0.65) | 0.481 (0.66) | 0.701 (0.76) |
| 4 | 1.755 (2.07) | 0.909 (0.92) | 0.587 (0.92) | 0.847 (0.87) |
| 5 | 1.940 (2.08) | 0.983 (0.98) | 0.944 (0.98) | 0.939 (0.95) |

- **Gaps above 10 %:** MAE in S1 (−30 %, ours better), S2 (+25 %), S3 (+42 %) and S4 (−15 %, ours better); R² in S3 (−11.5 %); F1 in S3 (−27 %) and S4 (−36 %).
- **19 of the 20 paper values lie inside our per-fold range** (5 folds × 5 seeds) [phase1_L0_fold_spread]. The exception is S4 F1, explained by the dataset having 13 Saturation rows against 5 % in Fig. 5.
- Per-sector explanations are in PHASE1_REPORT §3. **No bug is suspected**, so per R-11 we continue.

**Ladder, MAE (% VWC)** [phase1_ladder]. Bold marks the better of Adamo and persistence:

| Sector | L0 Adamo | L0 persist. | L1 Adamo | L2 Adamo | L2 persist. | L3 val Adamo | L3 val persist. |
|---|---|---|---|---|---|---|---|
| 1 | 1.195 | 3.304 | 2.017 | 2.160 | **1.812** | **7.014** | 7.803 |
| 2 | 0.752 | 1.938 | 0.940 | 0.934 | **0.776** | 7.416 | **5.583** |
| 3 | 5.225 | 13.272 | 9.377 | 7.148 | **6.123** | 15.850 | **9.240** |
| 4 | 1.755 | 3.190 | 2.278 | 3.137 | **2.521** | 2.282 | **1.715** |
| 5 | 1.940 | 4.040 | 2.653 | 4.194 | **3.587** | 2.536 | **2.151** |
| all | 1.516 | 3.349 | 2.149 | 2.666 | **2.223** | 3.863 | **3.030** |

At L1, purging removes 18.8 / 15.3 / 77.0 / 16.5 / 17.8 % of the training rows.

**R² of L0 Adamo, all rows vs in-season rows only** [phase1_r2_season]:

| | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| All rows | 0.958 | 0.970 | 0.575 | 0.909 | 0.983 |
| In-season rows | 0.111 | 0.501 | 0.575 | 0.480 | 0.548 |

**One-time test of Adamo (trained on train + validation, seed 42)** [test_log.csv, phase1_adamo]:

| Sector | In-season test MAE (n) | Dry-down test MAE (n) | Dry-down bias |
|---|---|---|---|
| 1 | 7.761 (189) | 24.538 (5,406) | +24.538 |
| 2 | 8.414 (117) | 29.133 (7,954) | +29.133 |
| 3 | 12.925 (134) | 11.541 (1) | −11.541 |
| 4 | 3.005 (960) | 18.906 (2,623) | +18.906 |
| 5 | 2.372 (967) | 43.521 (1,316) | +43.521 |
| all | 3.955 (2,367), R² 0.750 | 27.240 (17,300) | +27.239 |

**Split and events** [phase1_events_per_split]. Rows, with events seen by rows (A-21) in brackets:

| Sector | Ratios | Train | Val | Test | Dry-down test |
|---|---|---|---|---|---|
| 1 | 70/15/15 | 845 | 157 (8) | 189 (6) | 5,406 |
| 2 | 70/15/15 | 527 | 108 (43) | 117 (79) | 7,954 |
| 3 | 50/25/25 | 267 | 129 (14) | 134 (4) | 1 |
| 4 | 70/15/15 | 4,339 | 821 (10) | 960 (6) | 2,623 |
| 5 | 70/15/15 | 4,389 | 849 (7) | 967 (7) | 1,316 |

**Pooled exclusion** [phase1_pooled_exclusion]. Training rows removed:
- strict (validation, test and dry-down windows ± 24 h): **7,983 of 10,367**;
- in-season windows only: **2,997**;
- S1 loses 810 of 845 either way.

**Fault rule** [phase1_fault_counts]. Flagged readings out of all readings:

| Sector | Flagged / readings | Main causes |
|---|---|---|
| S1 | 2,790 / 10,743 | mostly out-of-range codes |
| S2 | 129 / 10,475 | — |
| S3 | 8,687 / 10,100 | 8,538 exact zeros after the probe failed |
| S4 | 551 / 10,922 | — |
| S5 | 3,100 / 12,166 | 1,221 spikes from the 97 % sawtooth band, 958 below the 5 % floor in the September dry-down |

The 5 % floor is below the 0.1 % quantile of positive readings in S1, S2 and S4 (9, 7 and 41).

**EC** [phase1_ec_check]:
- 90.4–94.7 % of moisture readings have an EC reading from the same probe within 1 s.
- Pearson EC vs moisture: 0.934 / 0.950 / 0.084 / 0.554 / 0.937 for S1–S5.
- So the EC column is bulk EC from the moisture probe, almost a copy of moisture in S1, S2 and S5. This explains its top rank in Fig. 7.

**Water PDP** [phase1_water_pdp]:
- Adamo's curves are non-decreasing in all 10 panels (Track R and Track M).
- On Track M, a full day's maximum water moves predicted moisture by 1.15 to 6.62 points.
- The unconstrained diagnostic XGBoost falls somewhere along the curve in every panel: by up to 13.75 points (Track R S3), and by 0.387 to 1.940 points on Track M.

### New figures
- `reports/figures/phase1_ladder_mae.png/.pdf`: MAE from L0 to L3 per sector, Adamo vs persistence, with paper Table 3 markers.
- `reports/figures/phase1_fault_rule.png/.pdf`: every reading per sector, coloured by fault flag, with counts.
- `reports/figures/phase1_water_pdp.png/.pdf`: predicted moisture against planned water, monotone Adamo vs unconstrained XGBoost, Track R and Track M.

### Deviations from the paper and new assumptions since Checkpoint 0
- Track M departs from the paper on purpose (R-01, R-02, R-04, R-05, R-10): true 24-h point target, fault rule, error codes set to missing, S5 at 0.4 L/min, and weather lagged 1 h (A-14). The paper uses the value at t.
- Purged CV (L1, L2) is not in the paper (A-12).
- S3 uses 50/25/25 instead of 70/15/15 (R-03 allows this).
- New assumptions: A-12 … A-22 (CV settings, centred cleaning filters only select rows, weather lag, day_period edges, AquaGuard moisture mapping, target tolerance order, timing convention, fault-rule parameters, season end, event counting, test-model training set).
- New decisions: D-07 … D-13.
- The Phase-0 plan proposed a per-sector training-mean baseline as well. It was dropped in favour of persistence only (R-11, D-08).

### What looks suspicious (and what was checked)
1. **Persistence beats Adamo on Track M** at L2 in every sector and at L3 in 4 of 5. Checks:
   - persistence is the same code at L0, where Adamo beats it 2–3×;
   - L0 reproduces Table 3;
   - L1 persistence equals L0 persistence exactly (same target, no training).
   
   We read it as a real property of the true 24-h point target: soil moisture changes little in 24 h outside irrigation days. It is not a pipeline bug.
2. **Our L0 MAE beats the paper in S1 (−30 %) and S4 (−15 %).** A result that looks too good is supposed to be suspected. Checks:
   - L0 uses the paper's own (leaky) protocol, and purging alone (L1) raises S1 MAE to 2.017;
   - the paper value lies inside our fold range.
3. **Dry-down test failure.** Bias equals MAE: Adamo over-predicts on average by 18.9 to 43.5 points in S1, S2, S4 and S5, and bias = MAE means every row is over-predicted. Trees cannot predict below the targets they were trained on.
4. **The monotone constraint hides confounding rather than removing it.** Without it, more water predicts *lower* moisture in every sector, because irrigation was triggered by dry soil.
5. **L3 R² is unstable on small validation sets:** S2 −1.166 with 108 rows, S1 0.137 with 157 rows. The validation windows are short and low-variance. This is another reason to select on MAE.
6. **S3 test has 4 events and only 17 rows with planned water > 0.** S3 test results will be noisy.
7. **The fault-rule step order was changed once before any training** (D-11).

### Open questions for the reviewer
- **Q1. Pooled exclusion: strict or in-season?**
  - Strict (validation, test and dry-down windows ± 24 h) leaves 2,384 of 10,367 pooled training rows.
  - In-season (validation and test windows) leaves 7,370.
  - We propose **in-season** for training and selecting pooled models. The dry-down test of pooled models would be reported with a note that other sectors' contemporaneous rows were in training.
- **Q2. Phase-2 selection rule** (to be written in DECISIONS before training). We propose:
  - the **unweighted mean over the 5 sectors of the per-sector validation MAE**, so that S4 and S5 do not dominate;
  - ties within 1 std over seeds go to the MILP-embeddable, then the simpler model;
  - pooled-row MAE reported as secondary.
- **Q3. Inner CV for tuning.** TimeSeriesSplit inside each sector's training split, with **3 folds and a 24-h gap**. S3 has only 267 training rows, so 5 folds would leave fewer than 50 rows per inner fold. Acceptable?
- **Q4. Dry-down in training.** We plan to keep dry-down rows out of training and selection everywhere, as R-03 says. Confirm that no Phase-2 variant may train on them. That would be the only way to fix the dry-down failure, and it would remove the out-of-season test.
- **Q5. Sequence models** (Phase 2 item 11). We recommend **not** adding TensorFlow:
  - the in-season training sets are 267–4,389 rows per sector with many gaps;
  - F1 lag features give the same past-only history to every model.
- **Q6. Compute budget.** The candidates × {A, B} × {F0, F1, F2, F2+EC} × 50 trials × 5 seeds will exceed 30 minutes in total. We propose running each feature set as a separate command and will give a time estimate before the first long run. Is there a preferred order (F0 first)?

### Plan for Phase 2 (after "continue")
1. Write D-14 in DECISIONS.md: primary metric MAE, secondary metrics, and the selection rule (Q2).
2. `src/features/f1.py`: past-only engineered features, with tests. Candidates:
   - moisture lags at 10 min, 1 h, 3 h, 6 h and 24 h;
   - rolling means and slopes;
   - time since the last irrigation;
   - litres applied in the past 24 h;
   - hour and day of year (sin/cos).
3. `src/models/zoo.py` with the 14 candidates, plus monotone XGBoost, LightGBM and HistGB (R-09).
4. Preprocessing per R-05: native NaN for trees; past-only forward fill, then the training median, for the other models.
5. `src/models/tune.py`: Optuna, 50 trials or 10 min per model, inner TimeSeriesSplit on train only. Score on validation over 5 seeds.
6. Outputs: `reports/tables/phase2_comparison.{md,csv}`, the bar chart with error bars, the model × sector error heatmap, and the water PDP of every monotone candidate.
7. Select the overall winner, the best MILP-embeddable model and the best F2 model. No test-set access.

---


## Checkpoint 0: paper read, data audited (2026-12-07)

### What was done
- Saved the task prompt as `CLAUDE.md`, with an appendix naming the input files:
  - paper: `p2irre.pdf`;
  - dataset: `Soil Moisture, Irrigation Actuator and Weather Dat/`.
- Created `.venv` (Python 3.11.7) and a pinned `requirements.txt`. Stack: numpy, pandas, scikit-learn, scipy, matplotlib, seaborn, optuna, shap, joblib, pyyaml, xgboost, lightgbm, plus pytest and their dependencies.
- Read all 17 pages of the paper and wrote `reports/PAPER_SPEC.md`. It covers:
  - the task, inputs, algorithm, preprocessing and protocol;
  - every reported number with page/table;
  - prediction-level results kept separate from decision-level results;
  - an inventory of every figure and table, the baselines, and open questions.
- Wrote `src/data/audit.py`, driven by `configs/audit.yaml` and `configs/paths.yaml`. It profiles the raw, merged and preprocessed layers and tests how the published targets and water features were built. It also re-runs the authors' unmodified stage-02 code, compares the target's class mix with Fig. 5, computes descriptive correlations, and previews three possible splits.
- Wrote `reports/DATA_AUDIT.md` (including the paper-variable → column table and the AquaGuard availability table), `ASSUMPTIONS.md` (A-01 … A-11), `DECISIONS.md` (D-01 … D-06) and `README.md`.
- **No model was trained. No split was locked. No test data was touched.**

### Commands to reproduce
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.data.audit --config configs/audit.yaml   # about 1 min
```

### Key tables (from `reports/tables/00_audit_tables.md`)

**Prediction results to beat** (paper Table 3, p. 11, 3-day Stratified Group CV, XGBoost per sector):

| Sector | F1-Macro | Accuracy | MAE | R² |
|---|---|---|---|---|
| 1 | 0.97 | 0.95 | 1.71 | 0.89 |
| 2 | 0.97 | 0.96 | 0.60 | 0.99 |
| 3 | 0.66 | 0.76 | 3.69 | 0.65 |
| 4 | 0.92 | 0.87 | 2.07 | 0.92 |
| 5 | 0.98 | 0.95 | 2.08 | 0.98 |

**Published preprocessed data** [00_preprocessed_profile]:

| Sector | Rows | From | To | Gaps > 24 h | Irrigation onsets | Last validated event |
|---|---|---|---|---|---|---|
| 1 | 9,531 | 2025-02-28 | 2025-09-04 | 15 | 100 | 2025-07-13 |
| 2 | 11,929 | 2025-02-28 | 2025-09-23 | 15 | 242 | 2025-07-13 |
| 3 | 1,118 | 2025-02-14 | 2025-06-25 | 20 | 61 | 2025-07-11 |
| 4 | 12,676 | 2025-03-01 | 2025-09-23 | 12 | 310 | 2025-08-31 |
| 5 | 11,814 | 2025-02-11 | 2025-09-22 | 13 | 122 | 2025-08-30 |

**How the published columns were built** [00_construction_best, 00_realised_horizon_rows]:
- All windows are counted in **rows** of the cleaned series. The row-based reconstruction matches 100 % of rows outside each file's last 144.
- Water volumes use **1.1 L/min in every sector**; the paper's Eq. 14 says 0.4 for S5.

| Sector | "144 rows ahead" = exactly 24 h | Median span (h) | 90th pct span (h) | Max span (h) |
|---|---|---|---|---|
| 1 | 48.3 % | 24.67 | 155.6 | 524.2 |
| 2 | 60.1 % | 24 | 122.5 | 601 |
| 3 | 0 % | 335.7 | 551.8 | 678 |
| 4 | 30.1 % | 24.33 | 117.3 | 416.3 |
| 5 | 19.1 % | 28.33 | 115 | 639.8 |

**Authors' code re-run vs published files** [00_authors_rerun_vs_published]: 6,233 / 8,236 / 0 / 8,764 / 7,320 rows against 9,531 / 11,929 / 1,118 / 12,676 / 11,814 published. The code no longer produces the published files.

**Split preview** [00_split_preview]. Irrigated rows in validation / test per sector:

| Option | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| A: common cut dates (CLAUDE.md default) | 0 / no test rows | 0 / 0 | no val or test rows | 16 / 0 | 6 / 0 |
| B: per-sector row quantiles | 0 / 0 | 0 / 0 | 25 / 6 | 8 / 0 | 2 / 0 |
| C: per-sector, irrigation season only | 14 / 40 | 161 / 213 | 25 / 6 | 44 / 17 | 15 / 8 |

### New figures
- `reports/figures/00_series_per_sector.png`: raw vs retained soil moisture per sector (our version of Fig. 4).
- `reports/figures/00_missingness.png`: daily availability of the sensors and of the rows kept.
- `reports/figures/00_distributions.png`: target and `water_vol_to_24h` histograms with the K_s thresholds.
- `reports/figures/00_class_distribution_vs_paper.png`: class mix of the target vs Fig. 5.
- `reports/figures/00_daily_water.png`: daily applied water per sector.

### Deviations from the paper and new assumptions
- The dataset differs from the paper's description:
  - the targets are row-windowed, not 24 h;
  - the S5 flow rate is 1.1 L/min, not 0.4;
  - the date range is Feb–Sep, not Mar–Oct;
  - Sector 3 ends 2025-06-25, whereas Fig. 4 shows data to late July;
  - the class mix differs from Fig. 5 by up to 21.7 pp. See DATA_AUDIT §5.
- **Confirmed from the paper:** the model choice was restricted to MILP-embeddable tree ensembles (p. 10). Linear models and neural networks are named as embeddable (p. 6) but were not tried.
- Proposed assumptions for Phase 1: A-01, A-02, A-04 … A-11 (ASSUMPTIONS.md).

### What looks suspicious
1. **High R² may come from regime separation, not from learning the response to irrigation.**
   - In S1 and S2 the target is bimodal: an irrigated season around 40–55 % and a post-irrigation plateau around 15–22 % that fills August–September (`00_distributions.png`).
   - An R² of 0.99 (S2) is reachable by telling the two regimes apart.
   - Under random 3-day blocks, neighbouring days of the same plateau are in training.
2. **Leakage in the paper's protocol.**
   - Random 3-day blocks with a forward 144-row target mean that rows near a block edge have target windows reaching into neighbouring blocks, which may be in the training folds.
   - With row-counted windows, a "24-h" target can reach 678 h ahead.
3. **`water_vol_to_24h` is endogenous.** Irrigation was triggered by falling moisture. The Spearman correlation between `water_vol_to_24h` and the realised moisture change is −0.011 / −0.057 / −0.222 / 0.132 / 0.079 [00_pearson_with_target].
4. **EC is the top SHAP feature** (Fig. 7) and correlates 0.935 / 0.953 with the target in S1 / S2. This is plausible (EC tracks the probe's water content), but it is a likely season proxy. The AquaGuard node cannot measure EC.
5. **F1-Macro is above Accuracy** in S1, S2 and S5 (Table 3) despite heavy class imbalance. Their metric computation may differ from ours.
6. **S5 has 1,406 rows below 5 % VWC (415 exactly 0)**, from the February segment and the September dry-down. This looks like a probe out of the substrate, not real soil moisture.

### Open questions for the reviewer
- **Q1. Target.** Use the published row-windowed `target_mean_24h` (faithful to the published data, A-04)? Or rebuild a true clock-time 24-h mean from the merged layer (faithful to the paper's definition)? We propose the published target for the Phase-1 reproduction. The clock-time target could then be added as a labelled robustness row in Phase 2/3. Is that acceptable?
- **Q2. Split.** The CLAUDE.md default (option A) leaves S1 and S3 without test data and has no irrigation in any test set. We recommend **option C**: per-sector chronological 70/15/15 within each sector's irrigation season, with a 144-row purge gap at each cut, and the post-season dry-down reported as a separate out-of-season test. Alternatives are B (all rows, per-sector cuts) or A with S3 evaluated only under the paper's CV. Which one should we lock?
- **Q3. Sector-5 rows near 0 % VWC.** Keep them (faithful; affects 12 % of S5), or exclude them as sensor faults with a documented rule? Default: keep for the reproduction and flag them.
- **Q4. pH/EC error codes** (S3: 28 rows, S5: 33 rows). Keep as published for the reproduction (A-09), and filter in our F1/F2 pipelines? Or keep them everywhere?
- **Q5. AquaGuard F2 set.**
  - Does the forecast feed provide surface pressure and wind speed?
  - How many soil-temperature probes are there, and at what depths?
  - Which moisture depth (10 / 30 / 60 cm) should stand in for the paper's single probe?
  - Default: F2 = soil_moisture, weather_temp, weather_humidity, weather_rain, weather_radiation, soil_temperature_0-7cm, quarter, day_period, water_vol_past_4h, water_vol_to_24h.
- **Q6. Paper CV details** (A-06): 5 folds, stratified on the row's target class, 3-day blocks from each sector's first timestamp, seed 42. Acceptable?

### Plan for Phase 1 (after "continue")
1. `src/data/load.py` and `src/features/build.py` (F0 features, published target), with pytest tests for split ordering and no-future-value features.
2. `src/data/split.py`: lock the split chosen in Q2 and save cut dates and indices to `data/splits/`; add a test that train, validation and test do not overlap in time.
3. `src/models/adamo.py`: per-sector XGBoost with defaults and a +1 monotone constraint on `water_vol_to_24h`, run under (a) the paper's 3-day Stratified Group CV and (b) our chronological split.
4. Naive baseline. Persistence is the natural floor: ŷ = current `soil_moisture`, since the target is the mean moisture of the next 24 h. Also a per-sector training mean.
5. Shared metric code: MAE, RMSE, R², F1-Macro, Accuracy, MAPE, max error, bias. Rows go to `reports/results.csv`; the one allowed test evaluation of Adamo goes to `reports/test_log.csv`.
6. `reports/tables/phase1_reproduction.md`. If the main metric (R², the paper's selection metric) differs by more than 10 % in any sector, stop and list causes. Given the data-version differences above, a gap in Sector 3 is likely.
