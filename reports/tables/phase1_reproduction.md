# Phase 1 reproduction of paper Table 3 (L0, Track R)

**R-08: Adamo's f_s is a regressor** (XGBoost regression of soil moisture; p. 8, Sec. 4.3: "training f_s as a regressor rather than a classifier is a structural requirement of the EDML paradigm"). MAE and R² are computed on its continuous prediction vs the target; F1-macro and Accuracy are computed after mapping both the prediction and the target to the five Table-2 classes (left-closed intervals, A-08). Primary metric = MAE on Track M (D-07).

**Approximate reproduction** (R-22). The main comparison column is the mean ± std across the 5 seed-level CV means (each seed: mean of its 5 fold scores). Difference % = (ours − paper) / paper. Gaps above 10 % are expected at L0 (R-11); each is explained per sector in reports/PHASE1_REPORT.md §3. The pooled out-of-fold column (A-07) is kept for continuity with Checkpoint 1.

| sector | metric | paper (Table 3, p. 11) | ours: mean ± std of 5 seed-level CV means (R-22) | difference % (R-22) | ours: pooled out-of-fold, mean ± std over 5 seeds (A-07) | difference % (pooled) |
|---|---|---|---|---|---|---|
| 1 | MAE | 1.71 | 1.192 ± 0.212 | -30.3 | 1.195 ± 0.215 | -30.1 |
| 1 | R2 | 0.89 | 0.957 ± 0.018 | 7.6 | 0.958 ± 0.019 | 7.7 |
| 1 | F1_macro | 0.97 | 0.914 ± 0.008 | -5.8 | 0.918 ± 0.008 | -5.3 |
| 1 | Accuracy | 0.95 | 0.925 ± 0.010 | -2.6 | 0.925 ± 0.010 | -2.6 |
| 2 | MAE | 0.6 | 0.765 ± 0.013 | 27.4 | 0.752 ± 0.013 | 25.3 |
| 2 | R2 | 0.99 | 0.970 ± 0.001 | -2 | 0.970 ± 0.001 | -2 |
| 2 | F1_macro | 0.97 | 0.890 ± 0.007 | -8.3 | 0.910 ± 0.007 | -6.2 |
| 2 | Accuracy | 0.96 | 0.943 ± 0.005 | -1.7 | 0.944 ± 0.006 | -1.7 |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | 41.8 | 5.225 ± 0.427 | 41.6 |
| 3 | R2 | 0.65 | 0.510 ± 0.091 | -21.6 | 0.575 ± 0.077 | -11.5 |
| 3 | F1_macro | 0.66 | 0.584 ± 0.023 | -11.6 | 0.481 ± 0.009 | -27.1 |
| 3 | Accuracy | 0.76 | 0.701 ± 0.009 | -7.8 | 0.701 ± 0.010 | -7.8 |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | -14.8 | 1.755 ± 0.042 | -15.2 |
| 4 | R2 | 0.92 | 0.905 ± 0.003 | -1.6 | 0.909 ± 0.004 | -1.2 |
| 4 | F1_macro | 0.92 | 0.725 ± 0.022 | -21.1 | 0.587 ± 0.005 | -36.2 |
| 4 | Accuracy | 0.87 | 0.846 ± 0.008 | -2.8 | 0.847 ± 0.007 | -2.6 |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | -5.9 | 1.940 ± 0.063 | -6.7 |
| 5 | R2 | 0.98 | 0.977 ± 0.003 | -0.3 | 0.983 ± 0.001 | 0.3 |
| 5 | F1_macro | 0.98 | 0.943 ± 0.002 | -3.8 | 0.944 ± 0.002 | -3.7 |
| 5 | Accuracy | 0.95 | 0.939 ± 0.002 | -1.1 | 0.939 ± 0.002 | -1.1 |

## Secondary note: per-fold spread (5 folds × 5 seeds)

19 of 20 paper values lie inside the range of our 25 individual fold scores.

| sector | metric | paper | n_folds | fold_min | fold_mean | fold_max | paper_inside_fold_range |
|---|---|---|---|---|---|---|---|
| 1 | MAE | 1.71 | 25 | 0.641 | 1.192 | 3.056 | True |
| 1 | R2 | 0.89 | 25 | 0.813 | 0.957 | 0.995 | True |
| 1 | F1_macro | 0.97 | 25 | 0.789 | 0.914 | 0.987 | True |
| 1 | Accuracy | 0.95 | 25 | 0.823 | 0.925 | 0.985 | True |
| 2 | MAE | 0.6 | 25 | 0.365 | 0.765 | 1.521 | True |
| 2 | R2 | 0.99 | 25 | 0.923 | 0.97 | 0.997 | True |
| 2 | F1_macro | 0.97 | 25 | 0.655 | 0.89 | 1 | True |
| 2 | Accuracy | 0.96 | 25 | 0.889 | 0.943 | 1 | True |
| 3 | MAE | 3.69 | 25 | 3.18 | 5.231 | 7.871 | True |
| 3 | R2 | 0.65 | 25 | -0.28 | 0.51 | 0.864 | True |
| 3 | F1_macro | 0.66 | 25 | 0.269 | 0.584 | 0.893 | True |
| 3 | Accuracy | 0.76 | 25 | 0.527 | 0.701 | 0.925 | True |
| 4 | MAE | 2.07 | 25 | 1.24 | 1.764 | 3.112 | True |
| 4 | R2 | 0.92 | 25 | 0.794 | 0.905 | 0.971 | True |
| 4 | F1_macro | 0.92 | 25 | 0.444 | 0.725 | 0.864 | False |
| 4 | Accuracy | 0.87 | 25 | 0.751 | 0.846 | 0.906 | True |
| 5 | MAE | 2.08 | 25 | 1.148 | 1.958 | 3.151 | True |
| 5 | R2 | 0.98 | 25 | 0.93 | 0.977 | 0.997 | True |
| 5 | F1_macro | 0.98 | 25 | 0.889 | 0.943 | 0.997 | True |
| 5 | Accuracy | 0.95 | 25 | 0.888 | 0.939 | 0.997 | True |
