# Our results next to Adamo et al. (2026), under the paper's own protocol

**For the supervisor (P-09, 2026-12-09).** This document compares three things on the paper's own dataset and protocol:
- the values the paper publishes in Table 3 (p. 11);
- our reproduction of the paper's model (per-sector XGBoost with a monotone water constraint);
- our model, **ET-level-F1**: Extra Trees, one model per sector, the paper's 15 inputs plus 21 features built from past values only.

**The protocol is L0, the like-for-like setting.** It uses:
- the published preprocessed files, unchanged;
- the published target, which is the mean of soil-moisture rows i to i+143 of each file;
- the paper's grouped cross-validation (5 folds of 3-day blocks, stratified on the target's agronomic class), repeated with 5 seeds (42 to 46).

**Where the numbers come from.**
- **No model was trained or tuned for this document.** Every metric comes from the recorded Phase 4 L0 task records at tag `v1.1-trackR` (`data/interim/phase4/L0/tasks.jsonl`).
- `src/evaluation/p09_reports.py` turns those records into the tables below. It checks that every string equals the committed `reports/tables/phase4_trackR.csv`.
- **± = standard deviation over the 5 seed-level CV means.** Each seed-level mean is the mean of that seed's 5 fold scores.
- **Paper values** are quoted from Table 3, p. 11.
- **The two figures that need a fitted model** (Fig. 6 and Fig. 7 analogues) use **refits with the recorded hyperparameters**. Each one is labelled on the figure; the rules are in DECISIONS D-51.

**What the published values can and cannot tell us.** The comparison with Table 3 is **indicative**. Our numbers are averages over 5 seeds of our own fold assignment. The paper does not state its folds, seed, hyperparameters or how it aggregates the CV scores (PAPER_SPEC §3, §5). The comparison with **our reproduction** is the controlled one: same files, same folds and same seeds, with paired differences per seed.

---

## 1. Per-sector table: Table 3 metrics plus RMSE

How to read the marks:
- **✗** = ET's 5-seed mean does **not** beat the published value. For MAE and RMSE better means lower; for F1, accuracy and R² it means higher.
- **(=)** = ET is higher than the published value but equal to it when rounded to the paper's 2 decimals.
- **†** = ET is not better than the reproduction in all 5 seeds. This is the pre-set R-45 rule: "better" means paired, in every seed.
- **ET − reproduction** = the mean of the 5 paired seed differences.
- **RMSE is not reported in the paper**, so it has no published value and no ✗.

<!-- BEGIN comparison_by_metric -->
**F1-macro** (higher is better)

| Sector | Published (Table 3, p. 11) | Our reproduction | ET-level-F1 | ET − published | ET − reproduction |
|---|---|---|---|---|---|
| 1 | 0.97 | 0.914 ± 0.008 | 0.959 ± 0.005 ✗ | -0.011 (-1.1 %) | +0.045, better in 5/5 seeds |
| 2 | 0.97 | 0.890 ± 0.007 | 0.892 ± 0.014 ✗ | -0.078 (-8.0 %) | +0.003, better in 2/5 seeds † |
| 3 | 0.66 | 0.584 ± 0.023 | 0.725 ± 0.020 | +0.065 (+9.9 %) | +0.142, better in 5/5 seeds |
| 4 | 0.92 | 0.725 ± 0.022 | 0.816 ± 0.005 ✗ | -0.104 (-11.3 %) | +0.090, better in 5/5 seeds |
| 5 | 0.98 | 0.943 ± 0.002 | 0.974 ± 0.005 ✗ | -0.006 (-0.7 %) | +0.031, better in 5/5 seeds |

**Accuracy** (higher is better)

| Sector | Published (Table 3, p. 11) | Our reproduction | ET-level-F1 | ET − published | ET − reproduction |
|---|---|---|---|---|---|
| 1 | 0.95 | 0.925 ± 0.010 | 0.962 ± 0.004 | +0.012 (+1.2 %) | +0.036, better in 5/5 seeds |
| 2 | 0.96 | 0.943 ± 0.005 | 0.953 ± 0.004 ✗ | -0.007 (-0.8 %) | +0.009, better in 5/5 seeds |
| 3 | 0.76 | 0.701 ± 0.009 | 0.830 ± 0.020 | +0.070 (+9.2 %) | +0.129, better in 5/5 seeds |
| 4 | 0.87 | 0.846 ± 0.008 | 0.905 ± 0.005 | +0.035 (+4.0 %) | +0.059, better in 5/5 seeds |
| 5 | 0.95 | 0.939 ± 0.002 | 0.972 ± 0.004 | +0.022 (+2.3 %) | +0.033, better in 5/5 seeds |

**MAE (% VWC)** (lower is better)

| Sector | Published (Table 3, p. 11) | Our reproduction | ET-level-F1 | ET − published | ET − reproduction |
|---|---|---|---|---|---|
| 1 | 1.71 | 1.192 ± 0.212 | 0.800 ± 0.103 | -0.910 (-53.2 %) | -0.392, better in 5/5 seeds |
| 2 | 0.6 | 0.765 ± 0.013 | 0.515 ± 0.011 | -0.085 (-14.2 %) | -0.250, better in 5/5 seeds |
| 3 | 3.69 | 5.231 ± 0.406 | 2.764 ± 0.165 | -0.926 (-25.1 %) | -2.467, better in 5/5 seeds |
| 4 | 2.07 | 1.764 ± 0.055 | 1.318 ± 0.068 | -0.752 (-36.3 %) | -0.446, better in 5/5 seeds |
| 5 | 2.08 | 1.958 ± 0.068 | 1.369 ± 0.165 | -0.711 (-34.2 %) | -0.589, better in 5/5 seeds |

**R²** (higher is better)

| Sector | Published (Table 3, p. 11) | Our reproduction | ET-level-F1 | ET − published | ET − reproduction |
|---|---|---|---|---|---|
| 1 | 0.89 | 0.957 ± 0.018 | 0.979 ± 0.003 | +0.089 (+10.0 %) | +0.021, better in 5/5 seeds |
| 2 | 0.99 | 0.970 ± 0.001 | 0.984 ± 0.001 ✗ | -0.006 (-0.6 %) | +0.014, better in 5/5 seeds |
| 3 | 0.65 | 0.510 ± 0.091 | 0.867 ± 0.020 | +0.217 (+33.4 %) | +0.357, better in 5/5 seeds |
| 4 | 0.92 | 0.905 ± 0.003 | 0.946 ± 0.004 | +0.026 (+2.8 %) | +0.041, better in 5/5 seeds |
| 5 | 0.98 | 0.977 ± 0.003 | 0.984 ± 0.007 (=) | +0.004 (+0.4 %) | +0.007, better in 4/5 seeds † |

**RMSE (% VWC)** (lower is better)

| Sector | Published (Table 3, p. 11) | Our reproduction | ET-level-F1 | ET − published | ET − reproduction |
|---|---|---|---|---|---|
| 1 | not stated in the paper | 2.649 ± 0.468 | 1.848 ± 0.156 | — | -0.801, better in 5/5 seeds |
| 2 | not stated in the paper | 2.006 ± 0.019 | 1.316 ± 0.031 | — | -0.690, better in 5/5 seeds |
| 3 | not stated in the paper | 6.835 ± 0.605 | 3.480 ± 0.196 | — | -3.355, better in 5/5 seeds |
| 4 | not stated in the paper | 3.066 ± 0.056 | 2.272 ± 0.046 | — | -0.794, better in 5/5 seeds |
| 5 | not stated in the paper | 3.325 ± 0.126 | 2.405 ± 0.253 | — | -0.921, better in 5/5 seeds |
<!-- END comparison_by_metric -->

Counts, computed by the script from the table above (`reports/tables/p9_summary.csv`):

<!-- BEGIN summary -->
| comparison | cells | count |
|---|---|---|
| ET mean beats the published Table 3 value | 20 | 14 |
| … of which equal at the paper's 2-decimal precision | 20 | 1 |
| ET better than the reproduction in all 5 seeds (Table 3 metrics) | 20 | 18 |
| ET better than the reproduction in all 5 seeds (incl. RMSE) | 25 | 23 |
| ET mean beats the published value: F1_macro | 5 | 1 |
| ET mean beats the published value: Accuracy | 5 | 4 |
| ET mean beats the published value: MAE | 5 | 5 |
| ET mean beats the published value: R2 | 5 | 4 |
| Table 3 metrics in which ET's mean beats the published value: sector 1 | 4 | 3 |
| Table 3 metrics in which ET's mean beats the published value: sector 2 | 4 | 1 |
| Table 3 metrics in which ET's mean beats the published value: sector 3 | 4 | 4 |
| Table 3 metrics in which ET's mean beats the published value: sector 4 | 4 | 3 |
| Table 3 metrics in which ET's mean beats the published value: sector 5 | 4 | 3 |
<!-- END summary -->

## 2. Summary

**Against the published values:**
- ET's 5-seed mean beats the published Table 3 value in **14 of the 20** cells (5 sectors × 4 metrics).
- By metric, it beats **MAE in all 5 sectors**, accuracy and R² in 4 of 5, and **F1-macro in only 1 of 5**.
- It does **not** beat the published value in 6 cells:
  - F1-macro in S1, S2, S4 and S5;
  - accuracy in S2;
  - R² in S2.
- One of the 14 wins, R² in S5 (0.984 vs 0.98), is equal at the paper's 2-decimal precision.
- **Sector 3** is the only sector where ET beats all four published values.
- **Sector 2** is where ET beats the published values least: it wins only on MAE.

**Against our reproduction**, on the same folds and seeds:
- ET is better in all 5 seeds in **18 of the 20** Table 3 cells, and in 23 of the 25 cells once RMSE is included.
- The two exceptions are F1-macro in S2 (better in 2 of 5 seeds) and R² in S5 (better in 4 of 5 seeds).

**What limits all of this:**
- ET was selected from 66 configurations screened on the same CV (seed 42; REPORT §11.4).
- Every L0 number is optimistic because of the CV leak described in §3.
- So these are **CV comparisons, not tests on held-out data**.

## 3. Notes for the supervisor

1. **The dataset.**
   - Our copy of the dataset is **byte-identical to both public versions of the Mendeley record** (31 of 31 files, SHA-256 verified; DECISIONS D-45, `reports/tables/phase4_dataset_manifest.csv`).
   - Version 1 was the only version online when the paper appeared (P-04). The paper's data-availability statement (p. 16) cites that record (DOI `10.17632/c837v6p8ph`, no version).
   - So the files are identical to the dataset version the paper cites.
   - **Caution.** Three facts suggest that the data used to train Table 3 was not exactly these files (DATA_AUDIT §5; REPORT §2; N-3):
     - Fig. 4 (p. 9) shows Sector 3 data until late July, but the published S3 file ends on 2025-06-25.
     - The target's class mix differs from Fig. 5 (p. 10) by up to 21.7 percentage points.
     - The authors' published code does not regenerate the published preprocessed files.
2. **The Phase 1 reproduction gaps.** Our reproduction of the paper's model is **approximate** (`reports/tables/phase1_reproduction.md`; difference = (ours − paper) / paper).
   - **R²** is within 8 % of Table 3 in 4 of 5 sectors. S3 is the exception: 0.510 vs 0.65, −21.6 %.
   - **MAE** differs by more than 10 % in 4 sectors, in both directions: S1 −30.3 %, S2 +27.4 %, S3 +41.8 %, S4 −14.8 %. S5 is within 10 % (−5.9 %).
   - **F1-macro** is lower than the paper in every sector, by 3.8 % (S5) to 21.1 % (S4).
   - **Accuracy** is within 8 % everywhere (−1.1 % to −7.8 %).
   - 19 of the 20 paper values fall inside the range of our 25 individual fold scores. The exception is F1-macro in S4.
   - **Likely causes:**
     - the hyperparameters are not stated in the paper (we use xgboost defaults, A-05);
     - the number of folds, the stratification label and the fold seed are not stated (A-06);
     - the evidence in note 1 that the training data differed from the published files.
3. **The CV leak.** The paper's CV puts random 3-day blocks into folds. Each row's target averages the next 144 rows, which reach into the neighbouring block, and that block is often in the training folds. So **every L0 number, the paper's included, is optimistic**.
   - The size of this effect is measured under a purged CV (L1). Those numbers are labelled "superseded" and their fix is deferred (BUG_LOG B-02, P-09), so they are not used here.
4. **Fair-use notes.**
   - ET uses 21 more inputs than the paper's model. All 21 are computed from past values only (unit-tested).
   - Like the paper's model, ET takes the planned water volume over the target window (`water_vol_to_24h`) as an input.
   - ET has **no monotone water constraint**. The paper's model has one (p. 10). See the Fig. 6 analogue in §4.2.

## 4. Side-by-side figures

Every figure is in `reports/supervisor/figures/` as PNG (300 dpi) and PDF. The paper figures about the prediction model are Table 3, Fig. 5, Fig. 6 and Fig. 7 (PAPER_SPEC §7). Figs. 8 to 11 concern the MILP and are not reproduced, because they need the optimisation model.

### 4.1 Table 3 → `A_table3_side_by_side.png`
Five panels: F1-macro, accuracy, MAE, R² and RMSE per sector. Each panel shows our reproduction and ET-level-F1 as bars (mean ± std over 5 seeds), with the published value as a black diamond. RMSE has no diamond because the paper does not report it.

### 4.2 Fig. 5 (p. 10, class distribution) → `A_fig5_side_by_side.png`
- **What it shows.** Pie charts of the five agronomic classes (Table 2 thresholds) per sector, in three rows:
  - the target, over all rows;
  - the reproduction's out-of-fold predictions;
  - ET's out-of-fold predictions.
  
  Predictions are pooled over the 5 seeds. No refit was needed: the shares come from the recorded fold predictions.
- **Shares in %** (`reports/tables/p9_class_shares.csv`):

<!-- BEGIN class_shares_both -->
| Sector | Series | Danger | Stress | Optimal | Excess | Saturation |
|---|---|---|---|---|---|---|
| 1 | target | 19.5 | 44.7 | 35.8 | 0.0 | 0.0 |
| 1 | reproduction (out-of-fold) | 18.6 | 44.4 | 37.0 | 0.0 | 0.0 |
| 1 | ET-level-F1 (out-of-fold) | 20.8 | 41.5 | 37.7 | 0.0 | 0.0 |
| 2 | target | 60.5 | 14.2 | 25.4 | 0.0 | 0.0 |
| 2 | reproduction (out-of-fold) | 59.1 | 14.2 | 26.6 | 0.0 | 0.0 |
| 2 | ET-level-F1 (out-of-fold) | 61.4 | 12.1 | 26.4 | 0.0 | 0.0 |
| 3 | target | 0.0 | 0.7 | 55.7 | 23.3 | 20.2 |
| 3 | reproduction (out-of-fold) | 0.0 | 0.0 | 58.3 | 28.5 | 13.1 |
| 3 | ET-level-F1 (out-of-fold) | 0.0 | 0.0 | 60.0 | 28.1 | 11.9 |
| 4 | target | 0.0 | 58.1 | 35.9 | 5.8 | 0.1 |
| 4 | reproduction (out-of-fold) | 0.0 | 54.6 | 40.6 | 4.8 | 0.0 |
| 4 | ET-level-F1 (out-of-fold) | 0.0 | 56.7 | 38.6 | 4.6 | 0.0 |
| 5 | target | 24.4 | 43.0 | 32.6 | 0.0 | 0.0 |
| 5 | reproduction (out-of-fold) | 24.9 | 44.0 | 31.1 | 0.0 | 0.0 |
| 5 | ET-level-F1 (out-of-fold) | 23.2 | 44.0 | 32.8 | 0.0 | 0.0 |
<!-- END class_shares_both -->

- **The paper's Fig. 5 values cannot be checked against these.** Fig. 5 describes "the training data" of the paper, and our target shares differ from it (note 1 above; DATA_AUDIT §5).

### 4.3 Fig. 6 (p. 11, sensitivity to added irrigation) → `A_fig6_side_by_side.png`
- **What it shows.** The predicted gain Δ_VWC = f(x, w + Δw) − f(x, w) for +10, +30, +60, +120 and +180 min of irrigation, with 1.1 L/min in every sector (the published volumes; A-26). Box plots per sector, reproduction next to ET.
- **Refit, labelled.** Each of the 5 seed-42 fold models was refitted with its recorded hyperparameters and scored on its own test rows, so every row is scored once, out of fold (D-51 (3), A-27).
- **Identity check.** The refits reproduce the recorded fold predictions (`reports/tables/p9_refit_identity.csv`):

<!-- BEGIN identity -->
| Model | Fig. 6 refits: max \|refit − recorded prediction\| (% VWC), 25 fold models | Fig. 7 refits: max \|Σ SHAP + base − prediction\| (% VWC) |
|---|---|---|
| ET-level-F1 | 0.0e+00 | 8.5e-13 |
| reproduction | 0.0e+00 | 6.9e-05 |
<!-- END identity -->

- **Values.** Median Δ_VWC [quartiles] in % VWC, and the share of rows where the predicted gain is negative (`reports/tables/p9_sensitivity_boxstats.csv`):

<!-- BEGIN sensitivity_both -->
| Sector | Model | +10 min | +30 min | +60 min | +120 min | +180 min |
|---|---|---|---|---|---|---|
| 1 | reproduction | +0.000 [+0.000, +0.068]; < 0: 0.0 % | +0.000 [+0.000, +0.083]; < 0: 0.0 % | +0.166 [+0.052, +0.470]; < 0: 0.0 % | +0.178 [+0.066, +0.495]; < 0: 0.0 % | +0.335 [+0.095, +0.791]; < 0: 0.0 % |
| 1 | ET-level-F1 | +0.434 [+0.014, +0.638]; < 0: 13.8 % | +0.917 [+0.035, +1.451]; < 0: 16.1 % | +1.888 [+0.064, +2.574]; < 0: 16.1 % | +2.914 [+0.100, +4.041]; < 0: 16.1 % | +3.679 [+0.113, +4.730]; < 0: 17.3 % |
| 2 | reproduction | +0.000 [+0.000, +0.000]; < 0: 0.0 % | +0.082 [+0.000, +0.151]; < 0: 0.0 % | +0.083 [+0.000, +0.183]; < 0: 0.0 % | +0.118 [+0.035, +0.264]; < 0: 0.0 % | +0.122 [+0.042, +0.285]; < 0: 0.0 % |
| 2 | ET-level-F1 | +0.198 [+0.032, +0.246]; < 0: 13.4 % | +0.610 [+0.093, +0.860]; < 0: 16.1 % | +1.074 [+0.162, +1.500]; < 0: 18.1 % | +1.382 [+0.233, +2.052]; < 0: 19.5 % | +1.483 [+0.226, +2.212]; < 0: 21.3 % |
| 3 | reproduction | +0.000 [+0.000, +0.176]; < 0: 0.0 % | +0.108 [+0.000, +1.295]; < 0: 0.0 % | +0.330 [+0.000, +3.829]; < 0: 0.0 % | +0.830 [+0.060, +5.077]; < 0: 0.0 % | +1.998 [+0.244, +7.037]; < 0: 0.0 % |
| 3 | ET-level-F1 | -0.008 [-0.191, +0.149]; < 0: 53.8 % | -0.001 [-0.434, +0.591]; < 0: 50.6 % | +0.005 [-0.897, +0.970]; < 0: 47.7 % | +0.054 [-1.172, +1.070]; < 0: 42.5 % | +0.190 [-0.670, +1.122]; < 0: 38.2 % |
| 4 | reproduction | +0.000 [+0.000, +1.581]; < 0: 0.0 % | +0.008 [+0.000, +2.015]; < 0: 0.0 % | +0.177 [+0.000, +2.329]; < 0: 0.0 % | +0.643 [+0.066, +2.814]; < 0: 0.0 % | +0.727 [+0.141, +3.145]; < 0: 0.0 % |
| 4 | ET-level-F1 | +0.000 [-0.018, +0.168]; < 0: 45.0 % | -0.003 [-0.086, +0.301]; < 0: 51.8 % | -0.012 [-0.213, +0.561]; < 0: 53.6 % | +0.001 [-0.179, +0.901]; < 0: 49.1 % | +0.029 [-0.129, +1.159]; < 0: 42.4 % |
| 5 | reproduction | +0.505 [+0.000, +1.844]; < 0: 0.0 % | +1.402 [+0.101, +4.395]; < 0: 0.0 % | +1.411 [+0.115, +4.599]; < 0: 0.0 % | +1.414 [+0.145, +4.607]; < 0: 0.0 % | +1.414 [+0.170, +4.611]; < 0: 0.0 % |
| 5 | ET-level-F1 | +0.220 [+0.011, +0.902]; < 0: 18.9 % | +0.654 [+0.012, +1.374]; < 0: 22.2 % | +0.955 [+0.000, +1.983]; < 0: 24.5 % | +1.002 [-0.030, +2.113]; < 0: 26.9 % | +1.006 [-0.035, +2.122]; < 0: 27.0 % |
<!-- END sensitivity_both -->

**Reading.**
- **The reproduction never predicts a loss from more water.** Its share of negative gains is 0 % in every sector and scenario, as its monotone constraint guarantees.
  - In many rows its predicted gain is exactly 0: at +10 min, 24.8 % (S5) to 81.8 % (S2) of rows.
  - Its median gain at +180 min is small in S1 (+0.335) and S2 (+0.122). It is larger in S3 (+1.998) and S5 (+1.414).
  - In S4 its median gain is +0.727, but its mean is +5.061 because a few rows gain up to +31.3 % VWC.
- **ET's median gain rises with the added water in S1, S2 and S5.**
  - From +10 to +180 min: S1 +0.434 → +3.679, S2 +0.198 → +1.483, S5 +0.220 → +1.006.
  - But ET has no monotone constraint. In 13.4 % to 27.0 % of rows in these sectors, more water lowers its prediction.
- **In S3 and S4, ET's median gain is about zero**: S3 −0.008 to +0.190; S4 0.000 to +0.029.
  - In S3, 38.2 % to 53.8 % of rows have negative gains; in S4, 42.4 % to 53.6 %.
  - As fitted, ET's water response in these two sectors is **not usable for irrigation decisions** without a monotone constraint.
- **The paper's Fig. 6 text (p. 11)** says increasing w_s "monotonically increased the predicted moisture gain" in mineral-soil sectors, and reports "high sensitivity (Δ_VWC ≈ +10 %)" for Sector 4.
  - Neither our reproduction nor ET shows a median gain near +10 % in S4.
  - The paper gives no numeric box values, so no number-level comparison is possible.

### 4.4 Fig. 7 (p. 12, global SHAP) → `A_fig7_side_by_side.png`
- **What it shows.** Mean |SHAP| per feature, unweighted mean over the 5 sectors (A-28). The reproduction has 15 features and ET has 36.
- **Refit, labelled.** One refit per sector on all rows:
  - reproduction: A-05 hyperparameters;
  - ET: the recorded set of seed 42, outer fold 0.
  
  TreeSHAP was run on 500 random rows per sector (D-51 (4)).
- **Top 10 features.** Reproduction (`reports/tables/p9_shap_global.csv`):

<!-- BEGIN shap_repro -->
| Rank | feature | mean \|SHAP\| (% VWC) |
|---|---|---|
| 1 | ec | 6.228 |
| 2 | quarter | 3.214 |
| 3 | soil_temperature_7-18cm | 2.440 |
| 4 | soil_moisture | 2.027 |
| 5 | water_vol_to_24h | 1.264 |
| 6 | ph | 0.606 |
| 7 | weather_pressure | 0.400 |
| 8 | weather_temp | 0.247 |
| 9 | weather_wind_speed | 0.229 |
| 10 | water_vol_past_4h | 0.210 |
<!-- END shap_repro -->

  ET-level-F1:

<!-- BEGIN shap_et -->
| Rank | feature | mean \|SHAP\| (% VWC) |
|---|---|---|
| 1 | doy_sin | 2.121 |
| 2 | quarter | 1.863 |
| 3 | sm_max_24h | 1.838 |
| 4 | sm_mean_6h | 1.274 |
| 5 | sm_mean_24h | 1.249 |
| 6 | doy_cos | 1.133 |
| 7 | soil_moisture | 0.851 |
| 8 | water_vol_to_24h | 0.673 |
| 9 | sm_lag_1h | 0.655 |
| 10 | hours_since_irrigation | 0.516 |
<!-- END shap_et -->

**Reading.**
- **The reproduction ranks the same five features at the top as the paper's Fig. 7 (p. 12)**: ec, quarter, soil_temperature_7-18cm, soil_moisture and water_vol_to_24h.
  - The order differs. The paper's order (PAPER_SPEC §6.1, read from the bar order; no values are printed) is ec > soil_temperature_7-18cm > soil_moisture > water_vol_to_24h > quarter.
  - In ours, quarter is second (3.214).
  - ec dominates in both (ours 6.228).
- **ET relies on different features.**
  - Calendar position: doy_sin 2.121, quarter 1.863, doy_cos 1.133.
  - Moisture history: sm_max_24h 1.838, sm_mean_6h 1.274, sm_mean_24h 1.249.
  - ec drops to 12th (0.489).
- **Why this matters for the L0 numbers.** Under random 3-day blocks, calendar features let a model place a test row between training rows from neighbouring dates. This is one way the CV leak (§3, note 3) can raise L0 accuracy. It applies to both models; ET uses it more.
- **Water input.** ET's mean \|SHAP\| for `water_vol_to_24h` per sector is 0.613 / 0.486 / 1.668 / 0.242 / 0.355 (S1–S5). The reproduction's is 0.350 / 0.999 / 1.783 / 2.228 / 0.958 (`reports/tables/p9_shap_by_sector.csv`).

## 5. Where this comes from
- **Script:** `src/evaluation/p09_reports.py`; config `configs/p09_reports.yaml`.
- **Rules fixed before any refit:** commit `9cec4f9` (P-09, D-51, A-26 … A-28).
- **Recorded results:** tag `v1.1-trackR`; `reports/tables/phase4_trackR.csv`, `phase4_trackR_by_metric.md`.
- **The methods-and-results document for ET alone:** `reports/paper/METHODS_AND_RESULTS.md` (no comparison with Adamo).
- **The earlier internal comparison** (`reports/SUPERVISOR_COMPARISON.md`, P-00) also covers Track M and the purged L1 results. P-09 makes L0 the like-for-like comparison.
