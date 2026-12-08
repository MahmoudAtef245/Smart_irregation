# Phase 4: candidates vs the Adamo reproduction under the paper's protocol (Track R; R-42 ... R-47)

Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer-fold scores, R-22). Nested CV: hyperparameters tuned inside each outer training fold (3 inner grouped folds, 30 trials). *vs reproduction*: **better** only if the finalist beats the reproduction in all 5 seeds on the same outer folds (paired). The paper column is **indicative**: protocol details the paper does not state differ (R-22); the data are byte-identical to the public record (R-48). Brackets are the **range over 5 seeds**, never a confidence interval (R-52).

**Aggregation (R-55).** Per-sector cells are not aggregated over sectors. Every "mean" over sectors in these tables is the **unweighted mean over the 5 sectors** (each sector counts once, whatever its row count; D-41, D-48), unless a column says *row-weighted* or *pooled*.¹

**Persistence (R-53)** = ŷ = soil_moisture(t), no training: the floor row. At L0 it is the recorded Phase 4 task; at L1 it is **computed on the recorded L1 outer test folds** (the test indices saved with the reproduction's L1 tasks). Checks: L0 vs Phase 4 L0 recorded persistence tasks, per fold (125): max |Δ| 0.0e+00; L0 vs Phase 1 results.csv pooled out-of-fold rows, per (sector, seed) (25): max |Δ| 0.0e+00; L1 vs Phase 1 results.csv pooled out-of-fold rows, per (sector, seed) (25): max |Δ| 0.0e+00.

**Caveats (R-47).** The paper's protocol has the issues found in Phase 1: a row-window target that can span far more than 24 h, a CV whose test windows leak into training (L0 → L1), and R² that mostly measures the season/plateau contrast. The Track M verdict (R-37, tag `v1.0-adamo-comparison`) remains the more reliable test.

**Selection (R-44 disclosure).** 66 configurations were screened (outer seed 42, 10 trials, L0) and the best 5 kept (R-50 re-screen for ET and RF). The seed-42 screening folds are the seed-42 outer folds used here, so the finalists were chosen on part of the data they are scored on. ET-level-F1 was put into L1 because it ranked 1st in the screen (R-51 step 1); xgb-level-F1 because it ranked 2nd in the L0 finals reported below (R-51 step 3). Both choices are slightly optimistic for the finalists, as was the paper's choice of XGBoost.

**Reproduction check:** the Phase 4 reproduction equals the Phase 1 numbers (max |difference| over units and metrics: screen 8.88e-16, L0 8.88e-16, L1 4.44e-16).

## Sectors won (better than the reproduction in all 5 seeds), per metric

Count of sectors (0–5); per-sector decisions, no averaging over sectors.

| level | configuration | MAE | RMSE | R2 | F1_macro | Accuracy |
|---|---|---|---|---|---|---|
| L0 | et \| level \| F1 | 5 | 5 | 4 | 4 | 5 |
| L0 | hgb_mono \| level \| F1 | 5 | 5 | 4 | 5 | 5 |
| L0 | lgbm \| level \| F1 | 5 | 4 | 4 | 5 | 5 |
| L0 | persistence | 0 | 0 | 0 | 0 | 0 |
| L0 | rf \| level \| F1 | 5 | 4 | 4 | 5 | 5 |
| L0 | xgb \| level \| F1 | 5 | 5 | 5 | 4 | 4 |
| L1 | et \| level \| F1 | 3 | 4 | 4 | 2 | 1 |
| L1 | persistence | 0 | 0 | 0 | 0 | 0 |
| L1 | xgb \| level \| F1 | 3 | 2 | 2 | 1 | 2 |

## L0: the paper's CV

Per sector; mean ± std over the 5 seed-level CV means; no averaging over sectors.

| sector | metric | paper Table 3 (p. 11), indicative | Adamo reproduction | et \| level \| F1 | et \| level \| F1: vs reproduction | rf \| level \| F1 | rf \| level \| F1: vs reproduction | hgb_mono \| level \| F1 | hgb_mono \| level \| F1: vs reproduction | xgb \| level \| F1 | xgb \| level \| F1: vs reproduction | lgbm \| level \| F1 | lgbm \| level \| F1: vs reproduction | persistence | persistence: vs reproduction |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MAE | 1.71 | 1.192 ± 0.212 | 0.800 ± 0.103 | better (5/5 seeds) | 0.699 ± 0.048 | better (5/5 seeds) | 0.683 ± 0.054 | better (5/5 seeds) | 0.796 ± 0.092 | better (5/5 seeds) | 0.819 ± 0.109 | better (5/5 seeds) | 3.307 ± 0.000 | not better (0/5 seeds) |
| 1 | RMSE | not stated in the paper | 2.649 ± 0.468 | 1.848 ± 0.156 | better (5/5 seeds) | 1.442 ± 0.108 | better (5/5 seeds) | 1.349 ± 0.079 | better (5/5 seeds) | 1.531 ± 0.131 | better (5/5 seeds) | 1.764 ± 0.171 | better (5/5 seeds) | 6.143 ± 0.006 | not better (0/5 seeds) |
| 1 | R2 | 0.89 | 0.957 ± 0.018 | 0.979 ± 0.003 | better (5/5 seeds) | 0.990 ± 0.002 | better (5/5 seeds) | 0.990 ± 0.001 | better (5/5 seeds) | 0.988 ± 0.002 | better (5/5 seeds) | 0.980 ± 0.004 | better (5/5 seeds) | 0.817 ± 0.001 | not better (0/5 seeds) |
| 1 | F1_macro | 0.97 | 0.914 ± 0.008 | 0.959 ± 0.005 | better (5/5 seeds) | 0.969 ± 0.001 | better (5/5 seeds) | 0.966 ± 0.003 | better (5/5 seeds) | 0.953 ± 0.022 | not better (4/5 seeds) | 0.947 ± 0.023 | better (5/5 seeds) | 0.524 ± 0.001 | not better (0/5 seeds) |
| 1 | Accuracy | 0.95 | 0.925 ± 0.010 | 0.962 ± 0.004 | better (5/5 seeds) | 0.973 ± 0.001 | better (5/5 seeds) | 0.971 ± 0.002 | better (5/5 seeds) | 0.960 ± 0.015 | better (5/5 seeds) | 0.954 ± 0.017 | better (5/5 seeds) | 0.780 ± 0.000 | not better (0/5 seeds) |
| 2 | MAE | 0.6 | 0.765 ± 0.013 | 0.515 ± 0.011 | better (5/5 seeds) | 0.504 ± 0.018 | better (5/5 seeds) | 0.566 ± 0.021 | better (5/5 seeds) | 0.550 ± 0.030 | better (5/5 seeds) | 0.563 ± 0.038 | better (5/5 seeds) | 1.953 ± 0.001 | not better (0/5 seeds) |
| 2 | RMSE | not stated in the paper | 2.006 ± 0.019 | 1.316 ± 0.031 | better (5/5 seeds) | 1.185 ± 0.046 | better (5/5 seeds) | 1.396 ± 0.028 | better (5/5 seeds) | 1.379 ± 0.078 | better (5/5 seeds) | 1.432 ± 0.110 | better (5/5 seeds) | 4.192 ± 0.001 | not better (0/5 seeds) |
| 2 | R2 | 0.99 | 0.970 ± 0.001 | 0.984 ± 0.001 | better (5/5 seeds) | 0.989 ± 0.001 | better (5/5 seeds) | 0.983 ± 0.001 | better (5/5 seeds) | 0.983 ± 0.003 | better (5/5 seeds) | 0.983 ± 0.003 | better (5/5 seeds) | 0.896 ± 0.001 | not better (0/5 seeds) |
| 2 | F1_macro | 0.97 | 0.890 ± 0.007 | 0.892 ± 0.014 | not better (2/5 seeds) | 0.937 ± 0.003 | better (5/5 seeds) | 0.902 ± 0.008 | better (5/5 seeds) | 0.910 ± 0.022 | better (5/5 seeds) | 0.918 ± 0.007 | better (5/5 seeds) | 0.597 ± 0.001 | not better (0/5 seeds) |
| 2 | Accuracy | 0.96 | 0.943 ± 0.005 | 0.953 ± 0.004 | better (5/5 seeds) | 0.972 ± 0.002 | better (5/5 seeds) | 0.960 ± 0.001 | better (5/5 seeds) | 0.957 ± 0.012 | not better (4/5 seeds) | 0.962 ± 0.001 | better (5/5 seeds) | 0.879 ± 0.001 | not better (0/5 seeds) |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | 2.764 ± 0.165 | better (5/5 seeds) | 3.908 ± 0.289 | better (5/5 seeds) | 3.544 ± 0.280 | better (5/5 seeds) | 3.582 ± 0.318 | better (5/5 seeds) | 3.583 ± 0.276 | better (5/5 seeds) | 13.250 ± 0.078 | not better (0/5 seeds) |
| 3 | RMSE | not stated in the paper | 6.835 ± 0.605 | 3.480 ± 0.196 | better (5/5 seeds) | 4.961 ± 0.351 | better (5/5 seeds) | 4.558 ± 0.391 | better (5/5 seeds) | 4.581 ± 0.379 | better (5/5 seeds) | 4.579 ± 0.360 | better (5/5 seeds) | 16.274 ± 0.073 | not better (0/5 seeds) |
| 3 | R2 | 0.65 | 0.510 ± 0.091 | 0.867 ± 0.020 | better (5/5 seeds) | 0.718 ± 0.055 | better (5/5 seeds) | 0.765 ± 0.048 | better (5/5 seeds) | 0.764 ± 0.049 | better (5/5 seeds) | 0.763 ± 0.053 | better (5/5 seeds) | -1.704 ± 0.095 | not better (0/5 seeds) |
| 3 | F1_macro | 0.66 | 0.584 ± 0.023 | 0.725 ± 0.020 | better (5/5 seeds) | 0.665 ± 0.009 | better (5/5 seeds) | 0.685 ± 0.009 | better (5/5 seeds) | 0.669 ± 0.025 | better (5/5 seeds) | 0.673 ± 0.027 | better (5/5 seeds) | 0.282 ± 0.002 | not better (0/5 seeds) |
| 3 | Accuracy | 0.76 | 0.701 ± 0.009 | 0.830 ± 0.020 | better (5/5 seeds) | 0.776 ± 0.011 | better (5/5 seeds) | 0.795 ± 0.015 | better (5/5 seeds) | 0.782 ± 0.026 | better (5/5 seeds) | 0.790 ± 0.020 | better (5/5 seeds) | 0.390 ± 0.004 | not better (0/5 seeds) |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | 1.318 ± 0.068 | better (5/5 seeds) | 1.373 ± 0.057 | better (5/5 seeds) | 1.355 ± 0.043 | better (5/5 seeds) | 1.255 ± 0.069 | better (5/5 seeds) | 1.327 ± 0.065 | better (5/5 seeds) | 3.198 ± 0.008 | not better (0/5 seeds) |
| 4 | RMSE | not stated in the paper | 3.066 ± 0.056 | 2.272 ± 0.046 | better (5/5 seeds) | 2.337 ± 0.038 | better (5/5 seeds) | 2.197 ± 0.085 | better (5/5 seeds) | 2.078 ± 0.056 | better (5/5 seeds) | 2.195 ± 0.048 | better (5/5 seeds) | 5.099 ± 0.005 | not better (0/5 seeds) |
| 4 | R2 | 0.92 | 0.905 ± 0.003 | 0.946 ± 0.004 | better (5/5 seeds) | 0.944 ± 0.003 | better (5/5 seeds) | 0.951 ± 0.005 | better (5/5 seeds) | 0.957 ± 0.005 | better (5/5 seeds) | 0.952 ± 0.001 | better (5/5 seeds) | 0.750 ± 0.005 | not better (0/5 seeds) |
| 4 | F1_macro | 0.92 | 0.725 ± 0.022 | 0.816 ± 0.005 | better (5/5 seeds) | 0.812 ± 0.006 | better (5/5 seeds) | 0.809 ± 0.014 | better (5/5 seeds) | 0.798 ± 0.025 | better (5/5 seeds) | 0.804 ± 0.009 | better (5/5 seeds) | 0.389 ± 0.001 | not better (0/5 seeds) |
| 4 | Accuracy | 0.87 | 0.846 ± 0.008 | 0.905 ± 0.005 | better (5/5 seeds) | 0.897 ± 0.005 | better (5/5 seeds) | 0.895 ± 0.008 | better (5/5 seeds) | 0.892 ± 0.013 | better (5/5 seeds) | 0.884 ± 0.011 | better (5/5 seeds) | 0.679 ± 0.001 | not better (0/5 seeds) |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | 1.369 ± 0.165 | better (5/5 seeds) | 1.765 ± 0.080 | better (5/5 seeds) | 1.617 ± 0.133 | better (5/5 seeds) | 1.466 ± 0.127 | better (5/5 seeds) | 1.677 ± 0.100 | better (5/5 seeds) | 4.074 ± 0.001 | not better (0/5 seeds) |
| 5 | RMSE | not stated in the paper | 3.325 ± 0.126 | 2.405 ± 0.253 | better (5/5 seeds) | 3.419 ± 0.179 | not better (2/5 seeds) | 2.920 ± 0.310 | better (5/5 seeds) | 2.521 ± 0.300 | better (5/5 seeds) | 3.242 ± 0.322 | not better (2/5 seeds) | 6.372 ± 0.009 | not better (0/5 seeds) |
| 5 | R2 | 0.98 | 0.977 ± 0.003 | 0.984 ± 0.007 | not better (4/5 seeds) | 0.969 ± 0.008 | not better (2/5 seeds) | 0.977 ± 0.008 | not better (2/5 seeds) | 0.988 ± 0.003 | better (5/5 seeds) | 0.970 ± 0.012 | not better (2/5 seeds) | 0.933 ± 0.001 | not better (0/5 seeds) |
| 5 | F1_macro | 0.98 | 0.943 ± 0.002 | 0.974 ± 0.005 | better (5/5 seeds) | 0.974 ± 0.003 | better (5/5 seeds) | 0.976 ± 0.007 | better (5/5 seeds) | 0.976 ± 0.003 | better (5/5 seeds) | 0.976 ± 0.002 | better (5/5 seeds) | 0.494 ± 0.000 | not better (0/5 seeds) |
| 5 | Accuracy | 0.95 | 0.939 ± 0.002 | 0.972 ± 0.004 | better (5/5 seeds) | 0.974 ± 0.003 | better (5/5 seeds) | 0.974 ± 0.006 | better (5/5 seeds) | 0.974 ± 0.003 | better (5/5 seeds) | 0.975 ± 0.003 | better (5/5 seeds) | 0.802 ± 0.000 | not better (0/5 seeds) |

## L1: purged CV (robustness, R-46 as amended by R-49 and R-51: ET-level-F1, the L0-final top 2 and the reproduction; persistence computed on the recorded folds, R-53)

Per sector; mean ± std over the 5 seed-level CV means; no averaging over sectors.

| sector | metric | Adamo reproduction | et \| level \| F1 | et \| level \| F1: vs reproduction | xgb \| level \| F1 | xgb \| level \| F1: vs reproduction | persistence | persistence: vs reproduction |
|---|---|---|---|---|---|---|---|---|
| 1 | MAE | 2.017 ± 0.594 | 1.671 ± 0.188 | not better (4/5 seeds) | 2.132 ± 0.405 | not better (2/5 seeds) | 3.307 ± 0.000 | not better (0/5 seeds) |
| 1 | RMSE | 4.396 ± 0.970 | 3.654 ± 0.274 | not better (4/5 seeds) | 4.284 ± 0.631 | not better (2/5 seeds) | 6.143 ± 0.006 | not better (0/5 seeds) |
| 1 | R2 | 0.874 ± 0.078 | 0.930 ± 0.010 | not better (4/5 seeds) | 0.862 ± 0.057 | not better (2/5 seeds) | 0.817 ± 0.001 | not better (1/5 seeds) |
| 1 | F1_macro | 0.853 ± 0.035 | 0.927 ± 0.015 | better (5/5 seeds) | 0.883 ± 0.020 | better (5/5 seeds) | 0.524 ± 0.001 | not better (0/5 seeds) |
| 1 | Accuracy | 0.877 ± 0.029 | 0.936 ± 0.014 | better (5/5 seeds) | 0.884 ± 0.019 | not better (4/5 seeds) | 0.780 ± 0.000 | not better (0/5 seeds) |
| 2 | MAE | 0.952 ± 0.025 | 0.700 ± 0.011 | better (5/5 seeds) | 0.787 ± 0.057 | better (5/5 seeds) | 1.953 ± 0.001 | not better (0/5 seeds) |
| 2 | RMSE | 2.228 ± 0.032 | 1.702 ± 0.026 | better (5/5 seeds) | 1.813 ± 0.158 | better (5/5 seeds) | 4.192 ± 0.001 | not better (0/5 seeds) |
| 2 | R2 | 0.966 ± 0.001 | 0.978 ± 0.001 | better (5/5 seeds) | 0.976 ± 0.004 | better (5/5 seeds) | 0.896 ± 0.001 | not better (0/5 seeds) |
| 2 | F1_macro | 0.865 ± 0.010 | 0.846 ± 0.016 | not better (1/5 seeds) | 0.877 ± 0.015 | not better (3/5 seeds) | 0.597 ± 0.001 | not better (0/5 seeds) |
| 2 | Accuracy | 0.926 ± 0.010 | 0.935 ± 0.004 | not better (3/5 seeds) | 0.941 ± 0.010 | better (5/5 seeds) | 0.879 ± 0.001 | not better (0/5 seeds) |
| 3 | MAE | 9.415 ± 0.302 | 9.348 ± 0.291 | not better (3/5 seeds) | 9.175 ± 0.204 | better (5/5 seeds) | 13.250 ± 0.078 | not better (0/5 seeds) |
| 3 | RMSE | 11.956 ± 0.468 | 11.404 ± 0.422 | better (5/5 seeds) | 11.570 ± 0.514 | not better (4/5 seeds) | 16.274 ± 0.073 | not better (0/5 seeds) |
| 3 | R2 | -0.252 ± 0.120 | -0.151 ± 0.080 | better (5/5 seeds) | -0.180 ± 0.119 | not better (4/5 seeds) | -1.704 ± 0.095 | not better (0/5 seeds) |
| 3 | F1_macro | 0.368 ± 0.015 | 0.347 ± 0.057 | not better (2/5 seeds) | 0.379 ± 0.031 | not better (4/5 seeds) | 0.282 ± 0.002 | not better (0/5 seeds) |
| 3 | Accuracy | 0.582 ± 0.013 | 0.580 ± 0.026 | not better (2/5 seeds) | 0.587 ± 0.033 | not better (4/5 seeds) | 0.390 ± 0.004 | not better (0/5 seeds) |
| 4 | MAE | 2.281 ± 0.108 | 1.930 ± 0.028 | better (5/5 seeds) | 2.230 ± 0.114 | not better (4/5 seeds) | 3.198 ± 0.008 | not better (0/5 seeds) |
| 4 | RMSE | 3.605 ± 0.117 | 3.140 ± 0.049 | better (5/5 seeds) | 3.324 ± 0.080 | not better (4/5 seeds) | 5.099 ± 0.005 | not better (0/5 seeds) |
| 4 | R2 | 0.875 ± 0.007 | 0.903 ± 0.004 | better (5/5 seeds) | 0.888 ± 0.013 | not better (4/5 seeds) | 0.750 ± 0.005 | not better (0/5 seeds) |
| 4 | F1_macro | 0.616 ± 0.030 | 0.698 ± 0.011 | better (5/5 seeds) | 0.646 ± 0.023 | not better (3/5 seeds) | 0.389 ± 0.001 | not better (0/5 seeds) |
| 4 | Accuracy | 0.806 ± 0.013 | 0.822 ± 0.014 | not better (3/5 seeds) | 0.786 ± 0.027 | not better (1/5 seeds) | 0.679 ± 0.001 | not better (0/5 seeds) |
| 5 | MAE | 2.660 ± 0.067 | 2.041 ± 0.251 | better (5/5 seeds) | 2.420 ± 0.159 | better (5/5 seeds) | 4.074 ± 0.001 | not better (0/5 seeds) |
| 5 | RMSE | 5.053 ± 0.098 | 4.120 ± 0.297 | better (5/5 seeds) | 4.495 ± 0.195 | better (5/5 seeds) | 6.372 ± 0.009 | not better (0/5 seeds) |
| 5 | R2 | 0.945 ± 0.004 | 0.961 ± 0.010 | better (5/5 seeds) | 0.955 ± 0.007 | better (5/5 seeds) | 0.933 ± 0.001 | not better (0/5 seeds) |
| 5 | F1_macro | 0.927 ± 0.003 | 0.928 ± 0.007 | not better (3/5 seeds) | 0.939 ± 0.007 | not better (4/5 seeds) | 0.494 ± 0.000 | not better (0/5 seeds) |
| 5 | Accuracy | 0.923 ± 0.003 | 0.929 ± 0.007 | not better (4/5 seeds) | 0.939 ± 0.007 | better (5/5 seeds) | 0.802 ± 0.000 | not better (0/5 seeds) |

## Paired MAE difference, model − reproduction, per seed (% VWC; negative = model better)

Same outer folds for every model (paired). Sector `mean` = **unweighted mean over the 5 sectors**. `min Δ`, `max Δ` = range over 5 seeds. All metrics: `phase4_trackR_paired.csv`.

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
| L1 | persistence | 1 | 1.387 | 1.582 | 1.353 | 0.286 | 1.84 | 1.29 | 0.286 | 1.84 | 0/5 | no |
| L1 | persistence | 2 | 0.992 | 1.044 | 0.993 | 0.981 | 0.995 | 1.001 | 0.981 | 1.044 | 0/5 | no |
| L1 | persistence | 3 | 3.51 | 4.11 | 3.72 | 3.83 | 4.004 | 3.835 | 3.51 | 4.11 | 0/5 | no |
| L1 | persistence | 4 | 0.959 | 0.898 | 0.804 | 1.07 | 0.854 | 0.917 | 0.804 | 1.07 | 0/5 | no |
| L1 | persistence | 5 | 1.489 | 1.486 | 1.385 | 1.35 | 1.362 | 1.414 | 1.35 | 1.489 | 0/5 | no |
| L1 | persistence | mean | 1.667 | 1.824 | 1.651 | 1.503 | 1.811 | 1.691 | 1.503 | 1.824 | 0/5 | no |

## L1 robustness (R-46): does the L0 advantage survive purged CV?

Δ = finalist MAE − reproduction MAE, mean over the 5 seeds (negative = finalist better). Sector `mean` = **unweighted mean over the 5 sectors**. `retained` = Δ L1 / Δ L0.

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

## Each model against persistence, on the published target (R-53, R-59)

Per sector, MAE mean over the 5 seeds; Δ = model − persistence, paired per seed (range over 5 seeds); skill = 1 − MAE / MAE_persistence (R-13). No averaging over sectors. All of this is **on the published target (the mean of rows i to i+143 of the file, often spanning far more than 24 h)**, where persistence is a weak floor; on Track M's true 24-h target no model beat persistence (R-37).

| level | configuration | sector | MAE | MAE persistence | Δ vs persistence | range over 5 seeds | better than persistence in all 5 seeds | skill (1 − MAE/MAE_pers) |
|---|---|---|---|---|---|---|---|---|
| L0 | Adamo reproduction | 1 | 1.192 | 3.307 | -2.115 | [-2.237, -1.737] | yes | 0.639 |
| L0 | Adamo reproduction | 2 | 0.765 | 1.953 | -1.188 | [-1.203, -1.175] | yes | 0.608 |
| L0 | Adamo reproduction | 3 | 5.231 | 13.25 | -8.019 | [-8.877, -7.707] | yes | 0.605 |
| L0 | Adamo reproduction | 4 | 1.764 | 3.198 | -1.435 | [-1.521, -1.404] | yes | 0.449 |
| L0 | Adamo reproduction | 5 | 1.958 | 4.074 | -2.116 | [-2.172, -2.039] | yes | 0.519 |
| L0 | et \| level \| F1 | 1 | 0.8 | 3.307 | -2.507 | [-2.590, -2.328] | yes | 0.758 |
| L0 | et \| level \| F1 | 2 | 0.515 | 1.953 | -1.438 | [-1.449, -1.420] | yes | 0.737 |
| L0 | et \| level \| F1 | 3 | 2.764 | 13.25 | -10.49 | [-10.918, -10.359] | yes | 0.791 |
| L0 | et \| level \| F1 | 4 | 1.318 | 3.198 | -1.881 | [-1.942, -1.783] | yes | 0.588 |
| L0 | et \| level \| F1 | 5 | 1.369 | 4.074 | -2.705 | [-2.905, -2.501] | yes | 0.664 |
| L0 | rf \| level \| F1 | 1 | 0.699 | 3.307 | -2.608 | [-2.643, -2.527] | yes | 0.789 |
| L0 | rf \| level \| F1 | 2 | 0.504 | 1.953 | -1.449 | [-1.474, -1.428] | yes | 0.742 |
| L0 | rf \| level \| F1 | 3 | 3.908 | 13.25 | -9.342 | [-9.968, -9.014] | yes | 0.705 |
| L0 | rf \| level \| F1 | 4 | 1.373 | 3.198 | -1.825 | [-1.893, -1.761] | yes | 0.571 |
| L0 | rf \| level \| F1 | 5 | 1.765 | 4.074 | -2.309 | [-2.400, -2.224] | yes | 0.567 |
| L0 | hgb_mono \| level \| F1 | 1 | 0.683 | 3.307 | -2.624 | [-2.678, -2.537] | yes | 0.794 |
| L0 | hgb_mono \| level \| F1 | 2 | 0.566 | 1.953 | -1.387 | [-1.417, -1.367] | yes | 0.71 |
| L0 | hgb_mono \| level \| F1 | 3 | 3.544 | 13.25 | -9.706 | [-10.168, -9.435] | yes | 0.732 |
| L0 | hgb_mono \| level \| F1 | 4 | 1.355 | 3.198 | -1.843 | [-1.884, -1.777] | yes | 0.576 |
| L0 | hgb_mono \| level \| F1 | 5 | 1.617 | 4.074 | -2.457 | [-2.650, -2.350] | yes | 0.603 |
| L0 | xgb \| level \| F1 | 1 | 0.796 | 3.307 | -2.511 | [-2.574, -2.352] | yes | 0.759 |
| L0 | xgb \| level \| F1 | 2 | 0.55 | 1.953 | -1.403 | [-1.439, -1.354] | yes | 0.718 |
| L0 | xgb \| level \| F1 | 3 | 3.582 | 13.25 | -9.668 | [-10.245, -9.242] | yes | 0.73 |
| L0 | xgb \| level \| F1 | 4 | 1.255 | 3.198 | -1.944 | [-2.020, -1.828] | yes | 0.608 |
| L0 | xgb \| level \| F1 | 5 | 1.466 | 4.074 | -2.608 | [-2.816, -2.485] | yes | 0.64 |
| L0 | lgbm \| level \| F1 | 1 | 0.819 | 3.307 | -2.488 | [-2.597, -2.317] | yes | 0.752 |
| L0 | lgbm \| level \| F1 | 2 | 0.563 | 1.953 | -1.39 | [-1.439, -1.344] | yes | 0.712 |
| L0 | lgbm \| level \| F1 | 3 | 3.583 | 13.25 | -9.667 | [-10.184, -9.276] | yes | 0.73 |
| L0 | lgbm \| level \| F1 | 4 | 1.327 | 3.198 | -1.871 | [-1.975, -1.820] | yes | 0.585 |
| L0 | lgbm \| level \| F1 | 5 | 1.677 | 4.074 | -2.398 | [-2.555, -2.313] | yes | 0.588 |
| L1 | Adamo reproduction | 1 | 2.017 | 3.307 | -1.29 | [-1.840, -0.286] | yes | 0.39 |
| L1 | Adamo reproduction | 2 | 0.952 | 1.953 | -1.001 | [-1.044, -0.981] | yes | 0.513 |
| L1 | Adamo reproduction | 3 | 9.415 | 13.25 | -3.835 | [-4.110, -3.510] | yes | 0.289 |
| L1 | Adamo reproduction | 4 | 2.281 | 3.198 | -0.917 | [-1.070, -0.804] | yes | 0.287 |
| L1 | Adamo reproduction | 5 | 2.66 | 4.074 | -1.414 | [-1.489, -1.350] | yes | 0.347 |
| L1 | et \| level \| F1 | 1 | 1.671 | 3.307 | -1.636 | [-1.933, -1.426] | yes | 0.495 |
| L1 | et \| level \| F1 | 2 | 0.7 | 1.953 | -1.253 | [-1.262, -1.234] | yes | 0.642 |
| L1 | et \| level \| F1 | 3 | 9.348 | 13.25 | -3.902 | [-4.391, -3.544] | yes | 0.295 |
| L1 | et \| level \| F1 | 4 | 1.93 | 3.198 | -1.268 | [-1.305, -1.231] | yes | 0.396 |
| L1 | et \| level \| F1 | 5 | 2.041 | 4.074 | -2.034 | [-2.304, -1.745] | yes | 0.499 |
| L1 | xgb \| level \| F1 | 1 | 2.132 | 3.307 | -1.175 | [-1.620, -0.534] | yes | 0.355 |
| L1 | xgb \| level \| F1 | 2 | 0.787 | 1.953 | -1.166 | [-1.254, -1.098] | yes | 0.597 |
| L1 | xgb \| level \| F1 | 3 | 9.175 | 13.25 | -4.075 | [-4.248, -3.900] | yes | 0.308 |
| L1 | xgb \| level \| F1 | 4 | 2.23 | 3.198 | -0.968 | [-1.064, -0.797] | yes | 0.303 |
| L1 | xgb \| level \| F1 | 5 | 2.42 | 4.074 | -1.654 | [-1.842, -1.512] | yes | 0.406 |

## Screening, post hoc, descriptive; does not change the verdict (R-54, R-58): screen ran seed 42 only

**What exists.** The screen ran **outer seed 42 only** (D-41, R-44), so a mean and range over 5 seeds do not exist for the screened candidates and cannot be made without re-running (not allowed). Instead: per candidate, the seed-42 L0 MAE difference against the reproduction in each sector, its **unweighted mean over the 5 sectors** and its range over the sectors; "better in all 5 sectors" replaces "in all 5 seeds". ET and RF use their R-50 re-screen. The second table checks selection optimism on the 5 finalists with the 5-seed finals: seed 42 = the folds the screen chose on; seeds 43–46 = folds not used for choosing (same rows, different fold assignment); it is the selection-effect evidence (R-58).

**Finding (R-58).** The advantage over the reproduction comes from the F1 past-data features (14 of the 15 candidates that win in all 5 sectors use F1), not from tree ensembles in general (the median screened candidate is worse than the reproduction, +0.187 % VWC).

| group | candidates | mean Δ < 0 | better in all 5 sectors (seed 42) | median mean Δ | best mean Δ | worst mean Δ |
|---|---|---|---|---|---|---|
| all screened | 66 | 20 | 15 | 0.187 | -0.806 | 5.024 |
| F0 | 33 | 2 | 1 | 0.221 | -0.192 | 5.024 |
| F1 | 33 | 18 | 14 | -0.165 | -0.806 | 2.338 |
| F1 excluding the 5 finalists | 28 | 13 | 9 | 0.16 | -0.533 | 2.338 |

| configuration | screen Δ seed 42 (10 trials) | finals Δ seed 42 (30 trials) | finals Δ seeds 43-46, mean | finals Δ seeds 43-46, range |
|---|---|---|---|---|
| et \| level \| F1 | -0.806 | -0.793 | -0.838 | [-0.911, -0.777] |
| rf \| level \| F1 | -0.558 | -0.494 | -0.542 | [-0.603, -0.516] |
| hgb_mono \| level \| F1 | -0.548 | -0.556 | -0.647 | [-0.691, -0.576] |
| xgb \| level \| F1 | -0.538 | -0.57 | -0.673 | [-0.777, -0.597] |
| lgbm \| level \| F1 | -0.533 | -0.557 | -0.596 | [-0.653, -0.547] |

| rank | configuration | feature set | score source | Δ S1 | Δ S2 | Δ S3 | Δ S4 | Δ S5 | mean Δ (unweighted over sectors) | min Δ over sectors | max Δ over sectors | sectors better | finalist |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | et \| level \| F1 | F1 | re-screen | -0.466 | -0.258 | -2.047 | -0.409 | -0.85 | -0.806 | -2.047 | -0.258 | 5 | True |
| 2 | rf \| level \| F1 | F1 | re-screen | -0.471 | -0.29 | -1.136 | -0.328 | -0.567 | -0.558 | -1.136 | -0.29 | 5 | True |
| 3 | hgb_mono \| level \| F1 | F1 | screen | -0.402 | -0.213 | -1.366 | -0.34 | -0.417 | -0.548 | -1.366 | -0.213 | 5 | True |
| 4 | xgb \| level \| F1 | F1 | screen | -0.366 | -0.228 | -1.213 | -0.39 | -0.495 | -0.538 | -1.213 | -0.228 | 5 | True |
| 5 | lgbm \| level \| F1 | F1 | screen | -0.224 | -0.195 | -1.25 | -0.41 | -0.587 | -0.533 | -1.25 | -0.195 | 5 | True |
| 6 | hgb \| level \| F1 | F1 | screen | -0.401 | -0.213 | -1.314 | -0.318 | -0.417 | -0.533 | -1.314 | -0.213 | 5 | False |
| 7 | lgbm_mono \| level \| F1 | F1 | screen | -0.297 | -0.201 | -1.238 | -0.317 | -0.572 | -0.525 | -1.238 | -0.201 | 5 | False |
| 8 | xgb_mono \| level \| F1 | F1 | screen | -0.389 | -0.289 | -0.946 | -0.411 | -0.438 | -0.495 | -0.946 | -0.289 | 5 | False |
| 9 | lgbm \| delta \| F1 | F1 | screen | -0.26 | -0.174 | -0.612 | -0.39 | -0.893 | -0.466 | -0.893 | -0.174 | 5 | False |
| 10 | lgbm_mono \| delta \| F1 | F1 | screen | -0.289 | -0.148 | -0.586 | -0.388 | -0.85 | -0.452 | -0.85 | -0.148 | 5 | False |
| 11 | hgb \| delta \| F1 | F1 | screen | -0.254 | -0.052 | -0.504 | -0.158 | -0.834 | -0.361 | -0.834 | -0.052 | 5 | False |
| 12 | hgb_mono \| delta \| F1 | F1 | screen | -0.247 | -0.053 | -0.401 | -0.167 | -0.821 | -0.338 | -0.821 | -0.053 | 5 | False |
| 13 | xgb \| delta \| F1 | F1 | screen | -0.251 | -0.055 | -0.423 | -0.116 | -0.796 | -0.328 | -0.796 | -0.055 | 5 | False |
| 14 | xgb_mono \| delta \| F1 | F1 | screen | -0.224 | -0.053 | -0.229 | -0.111 | -0.807 | -0.285 | -0.807 | -0.053 | 5 | False |
| 15 | et \| delta \| F1 | F1 | screen | -0.084 | 0.02 | -0.085 | -0.209 | -0.663 | -0.204 | -0.663 | 0.02 | 4 | False |
| 16 | et \| level \| F0 | F0 | screen | -0.16 | -0.105 | -0.232 | -0.034 | -0.429 | -0.192 | -0.429 | -0.034 | 5 | False |
| 17 | rf \| delta \| F1 | F1 | screen | -0.144 | 0.078 | 0.101 | -0.189 | -0.758 | -0.183 | -0.758 | 0.101 | 3 | False |
| 18 | mlp_ts \| level \| F1 | F1 | screen | -0.067 | 0.019 | -0.607 | -0.022 | -0.15 | -0.165 | -0.607 | 0.019 | 4 | False |
| 19 | mlp_ts \| delta \| F1 | F1 | screen | -0.002 | 0.028 | -0.133 | -0.01 | -0.382 | -0.1 | -0.382 | 0.028 | 4 | False |
| 20 | xgb \| level \| F0 | F0 | screen | 0.062 | -0.014 | -0.174 | 0.109 | -0.048 | -0.013 | -0.174 | 0.109 | 3 | False |
| 21 | hgb \| level \| F0 | F0 | screen | 0.157 | 0.001 | -0.045 | 0.076 | -0.05 | 0.028 | -0.05 | 0.157 | 2 | False |
| 22 | et \| delta \| F0 | F0 | screen | -0.013 | 0.014 | 0.696 | -0.073 | -0.369 | 0.051 | -0.369 | 0.696 | 3 | False |
| 23 | rf \| level \| F0 | F0 | screen | 0.038 | -0.062 | 0.199 | 0.076 | 0.01 | 0.052 | -0.062 | 0.199 | 1 | False |
| 24 | hgb_mono \| level \| F0 | F0 | screen | 0.156 | -0.014 | 0.12 | 0.008 | 0.025 | 0.059 | -0.014 | 0.156 | 1 | False |
| 25 | lgbm \| delta \| F0 | F0 | screen | -0.038 | 0.036 | 0.663 | -0.046 | -0.291 | 0.065 | -0.291 | 0.663 | 3 | False |
| 26 | mlp_ts \| delta \| F0 | F0 | screen | -0.107 | -0.017 | 0.301 | 0.192 | 0.098 | 0.093 | -0.107 | 0.301 | 2 | False |
| 27 | hgb \| delta \| F0 | F0 | screen | 0.015 | 0.026 | 0.775 | 0.08 | -0.373 | 0.104 | -0.373 | 0.775 | 1 | False |
| 28 | xgb_mono \| delta \| F0 | F0 | screen | 0.006 | 0.069 | 0.726 | 0.126 | -0.316 | 0.122 | -0.316 | 0.726 | 1 | False |
| 29 | xgb \| delta \| F0 | F0 | screen | -0.005 | 0.038 | 0.946 | 0.021 | -0.377 | 0.125 | -0.377 | 0.946 | 2 | False |
| 30 | dtree \| level \| F1 | F1 | screen | -0.237 | -0.195 | 0.658 | 0.222 | 0.175 | 0.125 | -0.237 | 0.658 | 2 | False |
| 31 | lgbm_mono \| delta \| F0 | F0 | screen | -0.018 | 0.032 | 0.962 | -0.039 | -0.236 | 0.14 | -0.236 | 0.962 | 3 | False |
| 32 | xgb_mono \| level \| F0 | F0 | screen | 0.053 | -0.028 | 0.626 | 0.149 | 0.032 | 0.166 | -0.028 | 0.626 | 1 | False |
| 33 | hgb_mono \| delta \| F0 | F0 | screen | 0.051 | 0.039 | 1.11 | 0.087 | -0.391 | 0.179 | -0.391 | 1.11 | 1 | False |
| 34 | rf \| delta \| F0 | F0 | screen | 0.079 | 0.056 | 1.067 | -0.071 | -0.161 | 0.194 | -0.161 | 1.067 | 2 | False |
| 35 | svr \| level \| F1 | F1 | screen | 0.035 | -0.05 | 1.262 | 0.053 | -0.325 | 0.195 | -0.325 | 1.262 | 2 | False |
| 36 | lgbm \| level \| F0 | F0 | screen | 0.409 | 0.064 | 0.096 | 0.056 | 0.476 | 0.22 | 0.056 | 0.476 | 0 | False |
| 37 | lgbm_mono \| level \| F0 | F0 | screen | -0.049 | 0.032 | 0.586 | 0.107 | 0.431 | 0.221 | -0.049 | 0.586 | 1 | False |
| 38 | svr \| delta \| F1 | F1 | screen | -0.065 | -0.04 | 1.409 | 0.118 | 0.025 | 0.289 | -0.065 | 1.409 | 2 | False |
| 39 | knn \| level \| F1 | F1 | screen | 0.217 | 0.134 | 1.142 | 0.126 | 0.064 | 0.337 | 0.064 | 1.142 | 0 | False |
| 40 | mlp_ts \| level \| F0 | F0 | screen | 0.054 | 0.035 | 0.808 | 0.257 | 0.539 | 0.339 | 0.035 | 0.808 | 0 | False |
| 41 | dtree \| delta \| F1 | F1 | screen | 0.094 | 0.347 | 1.64 | 0.209 | -0.404 | 0.377 | -0.404 | 1.64 | 1 | False |
| 42 | dtree \| level \| F0 | F0 | screen | 0.213 | 0.143 | 0.873 | 0.629 | 0.426 | 0.457 | 0.143 | 0.873 | 0 | False |
| 43 | lasso \| level \| F1 | F1 | screen | 0.557 | 0.092 | 1.472 | 0.405 | 0.272 | 0.56 | 0.092 | 1.472 | 0 | False |
| 44 | poly_ridge \| delta \| F1 | F1 | screen | 0.331 | 0.094 | 0.827 | 0.477 | 1.286 | 0.603 | 0.094 | 1.286 | 0 | False |
| 45 | lasso \| delta \| F1 | F1 | screen | 0.694 | 0.202 | 1.473 | 0.359 | 0.29 | 0.604 | 0.202 | 1.473 | 0 | False |
| 46 | linear \| delta \| F1 | F1 | screen | 0.767 | 0.21 | 1.404 | 0.503 | 0.298 | 0.636 | 0.21 | 1.404 | 0 | False |
| 47 | linear \| level \| F1 | F1 | screen | 0.767 | 0.21 | 1.404 | 0.503 | 0.298 | 0.636 | 0.21 | 1.404 | 0 | False |
| 48 | ridge \| level \| F1 | F1 | screen | 0.756 | 0.198 | 1.487 | 0.402 | 0.352 | 0.639 | 0.198 | 1.487 | 0 | False |
| 49 | ridge \| delta \| F1 | F1 | screen | 0.779 | 0.205 | 1.482 | 0.497 | 0.318 | 0.656 | 0.205 | 1.482 | 0 | False |
| 50 | svr \| level \| F0 | F0 | screen | 0.21 | 0.001 | 1.864 | 0.519 | 0.731 | 0.665 | 0.001 | 1.864 | 0 | False |
| 51 | dtree \| delta \| F0 | F0 | screen | 0.355 | 0.192 | 2.534 | 0.264 | 0.042 | 0.677 | 0.042 | 2.534 | 0 | False |
| 52 | knn \| level \| F0 | F0 | screen | 0.379 | 0.422 | 1.505 | 0.263 | 0.935 | 0.701 | 0.263 | 1.505 | 0 | False |
| 53 | svr \| delta \| F0 | F0 | screen | 0.359 | 0.04 | 2.691 | 0.53 | 0.779 | 0.88 | 0.04 | 2.691 | 0 | False |
| 54 | poly_ridge \| level \| F0 | F0 | screen | 0.498 | 0.245 | 0.902 | 1.071 | 2.584 | 1.06 | 0.245 | 2.584 | 0 | False |
| 55 | knn \| delta \| F1 | F1 | screen | 0.938 | 0.633 | 4.041 | 0.559 | 0.265 | 1.287 | 0.265 | 4.041 | 0 | False |
| 56 | knn \| delta \| F0 | F0 | screen | 1.251 | 0.874 | 3.958 | 0.862 | 1.136 | 1.616 | 0.862 | 3.958 | 0 | False |
| 57 | poly_ridge \| level \| F1 | F1 | screen | 0.277 | 0.077 | 0.054 | 0.41 | 8.252 | 1.814 | 0.054 | 8.252 | 0 | False |
| 58 | ridge \| level \| F0 | F0 | screen | 1.636 | 1.009 | 4.781 | 1.561 | 1.746 | 2.147 | 1.009 | 4.781 | 0 | False |
| 59 | lasso \| delta \| F0 | F0 | screen | 1.585 | 1.017 | 4.862 | 1.5 | 1.841 | 2.161 | 1.017 | 4.862 | 0 | False |
| 60 | linear \| level \| F0 | F0 | screen | 1.634 | 1.04 | 4.881 | 1.561 | 1.743 | 2.172 | 1.04 | 4.881 | 0 | False |
| 61 | linear \| delta \| F0 | F0 | screen | 1.634 | 1.04 | 4.881 | 1.561 | 1.743 | 2.172 | 1.04 | 4.881 | 0 | False |
| 62 | ridge \| delta \| F0 | F0 | screen | 1.62 | 0.991 | 4.947 | 1.502 | 1.821 | 2.176 | 0.991 | 4.947 | 0 | False |
| 63 | lasso \| level \| F0 | F0 | screen | 1.619 | 1.045 | 5.162 | 1.583 | 1.828 | 2.247 | 1.045 | 5.162 | 0 | False |
| 64 | hybrid \| delta \| F1 | F1 | screen | 1.427 | 2.171 | 5.818 | 2.819 | -0.542 | 2.338 | -0.542 | 5.818 | 1 | False |
| 65 | hybrid \| delta \| F0 | F0 | screen | 1.416 | 2.368 | 4.35 | 4.137 | -0.08 | 2.438 | -0.08 | 4.35 | 1 | False |
| 66 | poly_ridge \| delta \| F0 | F0 | screen | 0.575 | 0.245 | 0.881 | 0.684 | 22.73 | 5.024 | 0.245 | 22.73 | 0 | False |

## R-51 chain run summary

| step | stage | level | configurations | tasks | tasks_run | tasks_reused | start | end | wall_h | cpu_h_of_tasks_run | trials_below_designed | reruns | cap_hits_file_lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | robust_first | L1 | Adamo reproduction, et \| level \| F1 | 250 | 250 | 0 | 2026-12-08 05:59:12 | 2026-12-08 07:12:34 | 1.22 | 4.87 | 0 | 0 | 0 |
| 2 | final | L0 | Adamo reproduction, et \| level \| F1, hgb_mono \| level \| F1, lgbm \| level \| F1, persistence, rf \| level \| F1, xgb \| level \| F1 | 875 | 875 | 0 | 2026-12-08 07:12:34 | 2026-12-08 20:03:17 | 12.85 | 51.34 | 0 | 0 | 0 |
| 3 | robust_top2 | L1 | Adamo reproduction, xgb \| level \| F1 | 250 | 125 | 125 | 2026-12-08 20:03:17 | 2026-12-08 20:47:15 | 0.73 | 2.92 | 0 | 0 | 0 |

---

¹ **Reconciliation with Checkpoint 1 (R-55).** The reproduction's MAE goes 2.182 → 3.465 (L0 → L1) in these tables and 1.52 → 2.15 in the Checkpoint 1 ladder. The two use different aggregations. Here it is the unweighted mean over the 5 sectors of the per-sector CV means. The ladder pooled the out-of-fold predictions of all rows of all sectors (row-weighted). Sector S3 has the largest error (L0 5.231, L1 9.415) but only 1118 of 47068 rows, so it counts for 1/5 in the unweighted mean and much less when weighted by rows. Recomputed from the Phase 4 prediction files, the pooled values are 1.516 (L0) and 2.149 (L1), against the ladder's 1.516 and 2.149; the row-weighted mean of the per-sector MAEs is 1.526 and 2.155. Same predictions, same folds; only the weighting differs. [phase4_pooled_reconciliation]

| level | model | unweighted mean over sectors (Phase 4 tables) | row-weighted mean of the per-sector MAEs | pooled out-of-fold, all rows (computed here) | pooled, Phase 1 ladder (Checkpoint 1) | MAE S1 | MAE S2 | MAE S3 | MAE S4 | MAE S5 | rows S1 | rows S2 | rows S3 | rows S4 | rows S5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | Adamo reproduction | 2.182 | 1.526 | 1.516 | 1.516 | 1.192 | 0.765 | 5.231 | 1.764 | 1.958 | 9531 | 11929 | 1118 | 12676 | 11814 |
| L0 | persistence | 5.156 | 3.363 | 3.349 | 3.349 | 3.307 | 1.953 | 13.25 | 3.198 | 4.074 | 9531 | 11929 | 1118 | 12676 | 11814 |
| L1 | Adamo reproduction | 3.465 | 2.155 | 2.149 | 2.149 | 2.017 | 0.952 | 9.415 | 2.281 | 2.66 | 9531 | 11929 | 1118 | 12676 | 11814 |
| L1 | persistence | 5.156 | 3.363 | 3.349 | 3.349 | 3.307 | 1.953 | 13.25 | 3.198 | 4.074 | 9531 | 11929 | 1118 | 12676 | 11814 |
