# Phase 4: candidates vs the Adamo reproduction under the paper's protocol (Track R; R-42 ... R-47)

Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer-fold scores, R-22). Nested CV: hyperparameters tuned inside each outer training fold (3 inner grouped folds, 30 trials). *vs reproduction*: **better** only if the finalist beats the reproduction in all 5 seeds on the same outer folds (paired). The paper column is **indicative**: protocol details the paper does not state differ (R-22); the data are byte-identical to the public record (R-48). Persistence is a reference row.

**Caveats (R-47).** The paper's protocol has the issues found in Phase 1: a row-window target that can span far more than 24 h, a CV whose test windows leak into training (L0 → L1), and R² that mostly measures the season/plateau contrast. The Track M verdict (R-37, tag `v1.0-adamo-comparison`) remains the more reliable test.

**Selection (R-44 disclosure).** 66 configurations were screened (outer seed 42, 10 trials, L0) and the best 5 kept (R-50 re-screen for ET and RF). The seed-42 screening folds are the seed-42 outer folds used here, so the finalists were chosen on part of the data they are scored on. ET-level-F1 was put into L1 because it ranked 1st in the screen (R-51 step 1); xgb-level-F1 because it ranked 2nd in the L0 finals reported below (R-51 step 3). Both choices are slightly optimistic for the finalists, as was the paper's choice of XGBoost.

**Reproduction check:** the Phase 4 reproduction equals the Phase 1 numbers (max |difference| over units and metrics: screen 8.88e-16, L0 8.88e-16, L1 4.44e-16).

## Sectors won (better in all 5 seeds), per metric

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

## L0: the paper's CV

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

## L1: purged CV (robustness, R-46 as amended by R-49 and R-51: ET-level-F1, the L0-final top 2 and the reproduction)

| sector | metric | Adamo reproduction | et \| level \| F1 | et \| level \| F1: vs reproduction | xgb \| level \| F1 | xgb \| level \| F1: vs reproduction |
|---|---|---|---|---|---|---|
| 1 | MAE | 2.017 ± 0.594 | 1.671 ± 0.188 | not better (4/5 seeds) | 2.132 ± 0.405 | not better (2/5 seeds) |
| 1 | RMSE | 4.396 ± 0.970 | 3.654 ± 0.274 | not better (4/5 seeds) | 4.284 ± 0.631 | not better (2/5 seeds) |
| 1 | R2 | 0.874 ± 0.078 | 0.930 ± 0.010 | not better (4/5 seeds) | 0.862 ± 0.057 | not better (2/5 seeds) |
| 1 | F1_macro | 0.853 ± 0.035 | 0.927 ± 0.015 | better (5/5 seeds) | 0.883 ± 0.020 | better (5/5 seeds) |
| 1 | Accuracy | 0.877 ± 0.029 | 0.936 ± 0.014 | better (5/5 seeds) | 0.884 ± 0.019 | not better (4/5 seeds) |
| 2 | MAE | 0.952 ± 0.025 | 0.700 ± 0.011 | better (5/5 seeds) | 0.787 ± 0.057 | better (5/5 seeds) |
| 2 | RMSE | 2.228 ± 0.032 | 1.702 ± 0.026 | better (5/5 seeds) | 1.813 ± 0.158 | better (5/5 seeds) |
| 2 | R2 | 0.966 ± 0.001 | 0.978 ± 0.001 | better (5/5 seeds) | 0.976 ± 0.004 | better (5/5 seeds) |
| 2 | F1_macro | 0.865 ± 0.010 | 0.846 ± 0.016 | not better (1/5 seeds) | 0.877 ± 0.015 | not better (3/5 seeds) |
| 2 | Accuracy | 0.926 ± 0.010 | 0.935 ± 0.004 | not better (3/5 seeds) | 0.941 ± 0.010 | better (5/5 seeds) |
| 3 | MAE | 9.415 ± 0.302 | 9.348 ± 0.291 | not better (3/5 seeds) | 9.175 ± 0.204 | better (5/5 seeds) |
| 3 | RMSE | 11.956 ± 0.468 | 11.404 ± 0.422 | better (5/5 seeds) | 11.570 ± 0.514 | not better (4/5 seeds) |
| 3 | R2 | -0.252 ± 0.120 | -0.151 ± 0.080 | better (5/5 seeds) | -0.180 ± 0.119 | not better (4/5 seeds) |
| 3 | F1_macro | 0.368 ± 0.015 | 0.347 ± 0.057 | not better (2/5 seeds) | 0.379 ± 0.031 | not better (4/5 seeds) |
| 3 | Accuracy | 0.582 ± 0.013 | 0.580 ± 0.026 | not better (2/5 seeds) | 0.587 ± 0.033 | not better (4/5 seeds) |
| 4 | MAE | 2.281 ± 0.108 | 1.930 ± 0.028 | better (5/5 seeds) | 2.230 ± 0.114 | not better (4/5 seeds) |
| 4 | RMSE | 3.605 ± 0.117 | 3.140 ± 0.049 | better (5/5 seeds) | 3.324 ± 0.080 | not better (4/5 seeds) |
| 4 | R2 | 0.875 ± 0.007 | 0.903 ± 0.004 | better (5/5 seeds) | 0.888 ± 0.013 | not better (4/5 seeds) |
| 4 | F1_macro | 0.616 ± 0.030 | 0.698 ± 0.011 | better (5/5 seeds) | 0.646 ± 0.023 | not better (3/5 seeds) |
| 4 | Accuracy | 0.806 ± 0.013 | 0.822 ± 0.014 | not better (3/5 seeds) | 0.786 ± 0.027 | not better (1/5 seeds) |
| 5 | MAE | 2.660 ± 0.067 | 2.041 ± 0.251 | better (5/5 seeds) | 2.420 ± 0.159 | better (5/5 seeds) |
| 5 | RMSE | 5.053 ± 0.098 | 4.120 ± 0.297 | better (5/5 seeds) | 4.495 ± 0.195 | better (5/5 seeds) |
| 5 | R2 | 0.945 ± 0.004 | 0.961 ± 0.010 | better (5/5 seeds) | 0.955 ± 0.007 | better (5/5 seeds) |
| 5 | F1_macro | 0.927 ± 0.003 | 0.928 ± 0.007 | not better (3/5 seeds) | 0.939 ± 0.007 | not better (4/5 seeds) |
| 5 | Accuracy | 0.923 ± 0.003 | 0.929 ± 0.007 | not better (4/5 seeds) | 0.939 ± 0.007 | better (5/5 seeds) |

## Paired MAE difference, finalist − reproduction, per seed (% VWC; negative = finalist better)

Same outer folds for every model (paired). Sector `mean` = unweighted mean over the 5 sectors. All metrics: `phase4_trackR_paired.csv`.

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

## L1 robustness (R-46): does the L0 advantage survive purged CV?

Δ = finalist MAE − reproduction MAE, mean over the 5 seeds (negative = finalist better). `retained` = Δ L1 / Δ L0.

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

## R-51 chain run summary

| step | stage | level | configurations | tasks | tasks_run | tasks_reused | start | end | wall_h | cpu_h_of_tasks_run | trials_below_designed | reruns | cap_hits_file_lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | robust_first | L1 | Adamo reproduction, et \| level \| F1 | 250 | 250 | 0 | 2026-12-08 05:59:12 | 2026-12-08 07:12:34 | 1.22 | 4.87 | 0 | 0 | 0 |
| 2 | final | L0 | Adamo reproduction, et \| level \| F1, hgb_mono \| level \| F1, lgbm \| level \| F1, persistence, rf \| level \| F1, xgb \| level \| F1 | 875 | 875 | 0 | 2026-12-08 07:12:34 | 2026-12-08 20:03:17 | 12.85 | 51.34 | 0 | 0 | 0 |
| 3 | robust_top2 | L1 | Adamo reproduction, xgb \| level \| F1 | 250 | 125 | 125 | 2026-12-08 20:03:17 | 2026-12-08 20:47:15 | 0.73 | 2.92 | 0 | 0 | 0 |
