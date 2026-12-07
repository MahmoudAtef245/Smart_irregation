# Phase 3 results (one test run, phase_tag `phase3`; DECISIONS D-30 … D-33)

Source: `data/processed/phase3_test_predictions.csv` (+ the Phase 1 Adamo test predictions for R0). Every number below is computed from these files; nothing was re-predicted. MAE in % VWC.

## Frozen models

| id | model | role (frozen, R-30/R-31) |
|---|---|---|
| M1 | lasso-delta-F0 | overall winner; best MILP-embeddable |
| M2 | lasso-delta-F2 | best deployable |
| M3 | lgbm-mono-delta-F0 | best decision-usable (not better than persistence on validation) |
| M4 | adamo-type-xgb-timing | best Adamo: Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build |
| M5 | persistence | naive baseline |
| M6 | hybrid-v2 | reported, no role (R-31) |

## R-29 verdict (in-season test set)

- (a) The winner (lasso-delta-F0 (M1)) is better than adamo-type-xgb-timing (M4) on the in-season test set: MAE difference -2.234 % VWC (unweighted mean over sectors; block-bootstrap 95 % CI [-2.611, -1.762]), Wilcoxon signed-rank on the 5 per-sector MAEs p = 0.188, lower MAE in 4 of 5 sectors.
- (b) The winner (lasso-delta-F0 (M1)) is not distinguishable from persistence (M5) on the in-season test set: MAE difference +0.155 % VWC (unweighted mean over sectors; block-bootstrap 95 % CI [-0.230, +0.312]), Wilcoxon signed-rank on the 5 per-sector MAEs p = 0.625, lower MAE in 1 of 5 sectors.

## Overall (primary: unweighted mean of the sector MAEs)

| model_id | model | test_set | n_sectors | MAE_unweighted_mean | MAE_pooled_samples | RMSE_mean | R2_mean | MAPE_mean | F1_macro_mean | Accuracy_mean | bias_mean | max_abs_err | n_rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | lasso-delta-F0 | test | 5 | 4.112 | 3.052 | 5.954 | 0.251 | 8.835 | 0.508 | 0.743 | 1.574 | 29.89 | 2367 |
| M1 | lasso-delta-F0 | test_dry | 5 | 9.219 | 15.54 | 9.652 | -64.61 | 47.59 | 0.577 | 0.618 | 9.205 | 34.67 | 17300 |
| M2 | lasso-delta-F2 | test | 5 | 4.45 | 3.148 | 6.232 | 0.186 | 9.599 | 0.494 | 0.726 | 1.598 | 30.95 | 2367 |
| M2 | lasso-delta-F2 | test_dry | 5 | 9.465 | 15.8 | 9.922 | -63.26 | 48.27 | 0.594 | 0.641 | 8.57 | 32.48 | 17300 |
| M3 | lgbm-mono-delta-F0 | test | 5 | 4.338 | 3.011 | 6.102 | 0.199 | 9.463 | 0.519 | 0.741 | 1.809 | 33.93 | 2367 |
| M3 | lgbm-mono-delta-F0 | test_dry | 5 | 6.888 | 10.02 | 7.385 | -20.55 | 33.49 | 0.635 | 0.777 | 6.85 | 26.7 | 17300 |
| M4 | adamo-type-xgb-timing | test | 5 | 6.346 | 3.845 | 8.036 | -0.135 | 12.12 | 0.411 | 0.602 | -0.1 | 31.15 | 2367 |
| M4 | adamo-type-xgb-timing | test_dry | 5 | 26.07 | 27.66 | 26.41 | -135.7 | 147.8 | 0.078 | 0.114 | 21.47 | 58.17 | 17300 |
| M5 | persistence | test | 5 | 3.958 | 3.045 | 5.946 | 0.276 | 7.673 | 0.595 | 0.733 | 0.524 | 27 | 2367 |
| M5 | persistence | test_dry | 5 | 1.112 | 0.611 | 1.748 | 0.752 | 5.727 | 0.921 | 0.964 | 1.055 | 24 | 17300 |
| M6 | hybrid-v2 | test | 5 | 4.22 | 2.994 | 5.943 | 0.241 | 9.031 | 0.517 | 0.746 | 1.854 | 31.81 | 2367 |
| M6 | hybrid-v2 | test_dry | 5 | 6.697 | 9.421 | 7.251 | -26.18 | 31.28 | 0.629 | 0.733 | 6.687 | 33.49 | 17300 |
| R0 | adamo-reproduction | test | 5 | 6.895 | 3.955 | 8.804 | -0.345 | 12.97 | 0.459 | 0.61 | -0.643 | 32.24 | 2367 |
| R0 | adamo-reproduction | test_dry | 5 | 25.53 | 27.24 | 26.15 | -133.9 | 145.3 | 0.081 | 0.175 | 20.91 | 61.62 | 17300 |

## MAE per sector

| test_set | model_id | model | MAE S1 | MAE S2 | MAE S3 | MAE S4 | MAE S5 |
|---|---|---|---|---|---|---|---|
| test | M1 | lasso-delta-F0 | 7.054 | 5.69 | 2.776 | 2.881 | 2.159 |
| test | M2 | lasso-delta-F2 | 7.249 | 6.277 | 3.685 | 2.881 | 2.159 |
| test | M3 | lgbm-mono-delta-F0 | 6.568 | 7.325 | 2.994 | 2.559 | 2.245 |
| test | M4 | adamo-type-xgb-timing | 6.8 | 7.753 | 11.62 | 3.155 | 2.403 |
| test | M5 | persistence | 8.72 | 3.308 | 2.776 | 2.845 | 2.14 |
| test | M6 | hybrid-v2 | 6.571 | 6.729 | 2.961 | 2.702 | 2.136 |
| test | R0 | adamo-reproduction | 7.761 | 8.414 | 12.93 | 3.005 | 2.372 |
| test_dry | M1 | lasso-delta-F0 | 22.61 | 17.46 | 0.934 | 0.801 | 4.295 |
| test_dry | M2 | lasso-delta-F2 | 20.68 | 19.34 | 2.202 | 0.801 | 4.295 |
| test_dry | M3 | lgbm-mono-delta-F0 | 10.37 | 11.71 | 0.12 | 6.14 | 6.101 |
| test_dry | M4 | adamo-type-xgb-timing | 26.94 | 28.09 | 11.49 | 19.51 | 44.29 |
| test_dry | M5 | persistence | 0.262 | 0.187 | 0 | 0.721 | 4.388 |
| test_dry | M6 | hybrid-v2 | 15.39 | 7.973 | 1.495 | 3.848 | 4.786 |
| test_dry | R0 | adamo-reproduction | 24.54 | 29.13 | 11.54 | 18.91 | 43.52 |

## All metrics per sector (mean over seeds)

| model_id | model | sector | test_set | n_seeds | MAE | RMSE | R2 | F1_macro | Accuracy | max_abs_err | bias | n | MAPE_pct | MAE_seed_std |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | lasso-delta-F0 | 1 | test | 1 | 7.054 | 8.499 | 0.074 | 0.265 | 0.661 | 20.85 | -0.058 | 189 | 13.99 | 0 |
| M1 | lasso-delta-F0 | 1 | test_dry | 1 | 22.61 | 22.64 | -169.5 | 0 | 0 | 34.67 | 22.61 | 5406 | 109.1 | 0 |
| M1 | lasso-delta-F0 | 2 | test | 1 | 5.69 | 7.633 | -0.318 | 0.276 | 0.581 | 29.89 | 5.556 | 117 | 19.4 | 0 |
| M1 | lasso-delta-F0 | 2 | test_dry | 1 | 17.46 | 17.5 | -90.31 | 0.163 | 0.195 | 28.76 | 17.46 | 7954 | 102.4 | 0 |
| M1 | lasso-delta-F0 | 3 | test | 1 | 2.776 | 4.64 | 0.846 | 0.75 | 0.836 | 18.07 | -0.17 | 134 | 3.436 | 0 |
| M1 | lasso-delta-F0 | 3 | test_dry | 1 | 0.934 | 0.934 |  | 1 | 1 | 0.934 | 0.934 | 1 | 0.934 | 0 |
| M1 | lasso-delta-F0 | 4 | test | 1 | 2.881 | 4.71 | 0.174 | 0.543 | 0.821 | 21.08 | 1.589 | 960 | 3.862 | 0 |
| M1 | lasso-delta-F0 | 4 | test_dry | 1 | 0.801 | 1.104 | 0.885 | 1 | 1 | 7.08 | 0.768 | 2623 | 1.312 | 0 |
| M1 | lasso-delta-F0 | 5 | test | 1 | 2.159 | 4.291 | 0.48 | 0.709 | 0.815 | 24.91 | 0.953 | 967 | 3.485 | 0 |
| M1 | lasso-delta-F0 | 5 | test_dry | 1 | 4.295 | 6.083 | 0.51 | 0.724 | 0.897 | 23.91 | 4.258 | 1316 | 24.16 | 0 |
| M2 | lasso-delta-F2 | 1 | test | 1 | 7.249 | 8.644 | 0.042 | 0.265 | 0.661 | 22.81 | 1.25 | 189 | 14.72 | 0 |
| M2 | lasso-delta-F2 | 1 | test_dry | 1 | 20.68 | 20.81 | -143.1 | 0.083 | 0.115 | 32.48 | 20.68 | 5406 | 100.1 | 0 |
| M2 | lasso-delta-F2 | 2 | test | 1 | 6.277 | 8.347 | -0.576 | 0.261 | 0.573 | 30.95 | 6.153 | 117 | 21.45 | 0 |
| M2 | lasso-delta-F2 | 2 | test_dry | 1 | 19.34 | 19.41 | -111.4 | 0.163 | 0.195 | 31.95 | 19.34 | 7954 | 113.5 | 0 |
| M2 | lasso-delta-F2 | 3 | test | 1 | 3.685 | 5.167 | 0.809 | 0.691 | 0.761 | 24.87 | -1.952 | 134 | 4.482 | 0 |
| M2 | lasso-delta-F2 | 3 | test_dry | 1 | 2.202 | 2.202 |  | 1 | 1 | 2.202 | -2.202 | 1 | 2.202 | 0 |
| M2 | lasso-delta-F2 | 4 | test | 1 | 2.881 | 4.71 | 0.174 | 0.543 | 0.821 | 21.08 | 1.589 | 960 | 3.862 | 0 |
| M2 | lasso-delta-F2 | 4 | test_dry | 1 | 0.801 | 1.104 | 0.885 | 1 | 1 | 7.08 | 0.768 | 2623 | 1.312 | 0 |
| M2 | lasso-delta-F2 | 5 | test | 1 | 2.159 | 4.291 | 0.48 | 0.709 | 0.815 | 24.91 | 0.953 | 967 | 3.485 | 0 |
| M2 | lasso-delta-F2 | 5 | test_dry | 1 | 4.295 | 6.083 | 0.51 | 0.724 | 0.897 | 23.91 | 4.258 | 1316 | 24.16 | 0 |
| M3 | lgbm-mono-delta-F0 | 1 | test | 5 | 6.568 | 8.282 | 0.12 | 0.34 | 0.666 | 21.28 | 0.297 | 189 | 13.05 | 0.023 |
| M3 | lgbm-mono-delta-F0 | 1 | test_dry | 5 | 10.37 | 10.9 | -38.56 | 0.296 | 0.798 | 26.7 | 10.37 | 5406 | 49.75 | 0.253 |
| M3 | lgbm-mono-delta-F0 | 2 | test | 5 | 7.325 | 8.953 | -0.814 | 0.261 | 0.573 | 33.93 | 7.252 | 117 | 23.4 | 0.07 |
| M3 | lgbm-mono-delta-F0 | 2 | test_dry | 5 | 11.71 | 11.83 | -40.78 | 0.163 | 0.195 | 22.58 | 11.71 | 7954 | 68.21 | 0.345 |
| M3 | lgbm-mono-delta-F0 | 3 | test | 5 | 2.994 | 4.922 | 0.827 | 0.718 | 0.806 | 21.91 | -0.982 | 134 | 3.765 | 0.151 |
| M3 | lgbm-mono-delta-F0 | 3 | test_dry | 5 | 0.12 | 0.12 |  | 1 | 1 | 0.12 | -0.031 | 1 | 0.12 | 0.067 |
| M3 | lgbm-mono-delta-F0 | 4 | test | 5 | 2.559 | 4.093 | 0.376 | 0.565 | 0.853 | 14.73 | 1.333 | 960 | 3.448 | 0.051 |
| M3 | lgbm-mono-delta-F0 | 4 | test_dry | 5 | 6.14 | 6.555 | -3.092 | 1 | 1 | 14.2 | 6.128 | 2623 | 10.3 | 0.625 |
| M3 | lgbm-mono-delta-F0 | 5 | test | 5 | 2.245 | 4.259 | 0.488 | 0.709 | 0.806 | 23.9 | 1.143 | 967 | 3.643 | 0.011 |
| M3 | lgbm-mono-delta-F0 | 5 | test_dry | 5 | 6.101 | 7.515 | 0.252 | 0.716 | 0.892 | 25.75 | 6.08 | 1316 | 39.05 | 0.208 |
| M4 | adamo-type-xgb-timing | 1 | test | 5 | 6.8 | 8.269 | 0.123 | 0.265 | 0.661 | 20.36 | -0.133 | 189 | 13.44 | 0.005 |
| M4 | adamo-type-xgb-timing | 1 | test_dry | 5 | 26.94 | 27.12 | -243.7 | 0 | 0 | 39.82 | 26.94 | 5406 | 130 | 0.184 |
| M4 | adamo-type-xgb-timing | 2 | test | 5 | 7.753 | 10.05 | -1.288 | 0.24 | 0.564 | 31.15 | 7.689 | 117 | 26.28 | 0.146 |
| M4 | adamo-type-xgb-timing | 2 | test_dry | 5 | 28.09 | 28.16 | -235.7 | 0 | 0 | 39.92 | 28.09 | 7954 | 164.8 | 0.193 |
| M4 | adamo-type-xgb-timing | 3 | test | 5 | 11.62 | 13.03 | -0.217 | 0.332 | 0.245 | 27.67 | -10.84 | 134 | 12.7 | 0.794 |
| M4 | adamo-type-xgb-timing | 3 | test_dry | 5 | 11.49 | 11.49 |  | 0 | 0 | 11.49 | -11.49 | 1 | 11.49 | 1.725 |
| M4 | adamo-type-xgb-timing | 4 | test | 5 | 3.155 | 4.61 | 0.208 | 0.511 | 0.778 | 13.9 | 1.636 | 960 | 4.255 | 0.095 |
| M4 | adamo-type-xgb-timing | 4 | test_dry | 5 | 19.51 | 20.14 | -37.37 | 0.34 | 0.515 | 32.48 | 19.51 | 2623 | 32.89 | 0.328 |
| M4 | adamo-type-xgb-timing | 5 | test | 5 | 2.403 | 4.215 | 0.499 | 0.708 | 0.762 | 22.75 | 1.153 | 967 | 3.918 | 0.017 |
| M4 | adamo-type-xgb-timing | 5 | test_dry | 5 | 44.29 | 45.15 | -25.99 | 0.05 | 0.052 | 58.17 | 44.29 | 1316 | 399.8 | 0.417 |
| M5 | persistence | 1 | test | 1 | 8.72 | 11.1 | -0.58 | 0.394 | 0.571 | 27 | 0.36 | 189 | 17.07 | 0 |
| M5 | persistence | 1 | test_dry | 1 | 0.262 | 0.865 | 0.751 | 0.907 | 0.943 | 14 | 0.139 | 5406 | 1.353 | 0 |
| M5 | persistence | 2 | test | 1 | 3.308 | 4.87 | 0.463 | 0.575 | 0.632 | 26 | 0.812 | 117 | 10.54 | 0 |
| M5 | persistence | 2 | test_dry | 1 | 0.187 | 0.675 | 0.864 | 0.975 | 0.984 | 16 | 0.097 | 7954 | 1.18 | 0 |
| M5 | persistence | 3 | test | 1 | 2.776 | 4.766 | 0.838 | 0.75 | 0.836 | 19 | -1.104 | 134 | 3.483 | 0 |
| M5 | persistence | 3 | test_dry | 1 | 0 | 0 |  | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| M5 | persistence | 4 | test | 1 | 2.845 | 4.684 | 0.183 | 0.543 | 0.821 | 21 | 1.509 | 960 | 3.811 | 0 |
| M5 | persistence | 4 | test_dry | 1 | 0.721 | 1.05 | 0.896 | 1 | 1 | 7 | 0.688 | 2623 | 1.18 | 0 |
| M5 | persistence | 5 | test | 1 | 2.14 | 4.312 | 0.475 | 0.711 | 0.807 | 25 | 1.046 | 967 | 3.457 | 0 |
| M5 | persistence | 5 | test_dry | 1 | 4.388 | 6.148 | 0.499 | 0.721 | 0.895 | 24 | 4.351 | 1316 | 24.92 | 0 |
| M6 | hybrid-v2 | 1 | test | 1 | 6.571 | 8.133 | 0.152 | 0.466 | 0.698 | 18.96 | -0.457 | 189 | 12.92 | 0 |
| M6 | hybrid-v2 | 1 | test_dry | 1 | 15.39 | 16.08 | -85.02 | 0.242 | 0.56 | 33.49 | 15.39 | 5406 | 73.81 | 0 |
| M6 | hybrid-v2 | 2 | test | 1 | 6.729 | 8.427 | -0.607 | 0.286 | 0.581 | 31.81 | 6.436 | 117 | 21.38 | 0 |
| M6 | hybrid-v2 | 2 | test_dry | 1 | 7.973 | 8.335 | -19.73 | 0.181 | 0.207 | 19.01 | 7.967 | 7954 | 46.44 | 0 |
| M6 | hybrid-v2 | 3 | test | 1 | 2.961 | 4.677 | 0.844 | 0.583 | 0.828 | 18.66 | 0.988 | 134 | 3.758 | 0 |
| M6 | hybrid-v2 | 3 | test_dry | 1 | 1.495 | 1.495 |  | 1 | 1 | 1.495 | 1.495 | 1 | 1.495 | 0 |
| M6 | hybrid-v2 | 4 | test | 1 | 2.702 | 4.312 | 0.307 | 0.529 | 0.807 | 16.57 | 1.356 | 960 | 3.643 | 0 |
| M6 | hybrid-v2 | 4 | test_dry | 1 | 3.848 | 3.901 | -0.44 | 1 | 1 | 10.46 | 3.834 | 2623 | 6.418 | 0 |
| M6 | hybrid-v2 | 5 | test | 1 | 2.136 | 4.163 | 0.511 | 0.723 | 0.815 | 23.86 | 0.949 | 967 | 3.454 | 0 |
| M6 | hybrid-v2 | 5 | test_dry | 1 | 4.786 | 6.441 | 0.451 | 0.721 | 0.895 | 24.41 | 4.753 | 1316 | 28.23 | 0 |
| R0 | adamo-reproduction | 1 | test | 1 | 7.761 | 9.672 | -0.2 | 0.476 | 0.661 | 29.41 | -2.133 | 189 | 14.89 | 0 |
| R0 | adamo-reproduction | 1 | test_dry | 1 | 24.54 | 25.8 | -220.4 | 0.109 | 0.256 | 43.92 | 24.54 | 5406 | 118.5 | 0 |
| R0 | adamo-reproduction | 2 | test | 1 | 8.414 | 10.92 | -1.699 | 0.254 | 0.564 | 32.24 | 8.087 | 117 | 27.78 | 0 |
| R0 | adamo-reproduction | 2 | test_dry | 1 | 29.13 | 29.26 | -254.5 | 0.003 | 0.001 | 39.3 | 29.13 | 7954 | 170.9 | 0 |
| R0 | adamo-reproduction | 3 | test | 1 | 12.93 | 14.52 | -0.507 | 0.328 | 0.239 | 30.41 | -11.75 | 134 | 14.25 | 0 |
| R0 | adamo-reproduction | 3 | test_dry | 1 | 11.54 | 11.54 |  | 0 | 0 | 11.54 | -11.54 | 1 | 11.54 | 0 |
| R0 | adamo-reproduction | 4 | test | 1 | 3.005 | 4.692 | 0.18 | 0.525 | 0.797 | 17.46 | 1.502 | 960 | 4.063 | 0 |
| R0 | adamo-reproduction | 4 | test_dry | 1 | 18.91 | 19.68 | -35.63 | 0.24 | 0.564 | 35.19 | 18.91 | 2623 | 31.84 | 0 |
| R0 | adamo-reproduction | 5 | test | 1 | 2.372 | 4.217 | 0.498 | 0.712 | 0.79 | 23.55 | 1.081 | 967 | 3.854 | 0 |
| R0 | adamo-reproduction | 5 | test_dry | 1 | 43.52 | 44.46 | -25.17 | 0.05 | 0.052 | 61.62 | 43.52 | 1316 | 393.9 | 0 |

## Comparisons (difference x − y; moving-block bootstrap 95 % CI; Wilcoxon on per-sector MAEs, min attainable two-sided p with 5 sectors = 0.0625)

| comparison | x | y | test_set | n_sectors | n_rows | MAE_x_mean | MAE_y_mean | MAE_diff | ci95_lo | ci95_hi | wilcoxon_W | wilcoxon_p | sectors_won_by_x | per_sector_diff | result | pooled_rows_MAE_diff | pooled_rows_ci95_lo | pooled_rows_ci95_hi | pooled_rows_result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-29 (a): winner vs best Adamo | M1 | M4 | test | 5 | 2367 | 4.112 | 6.346 | -2.234 | -2.611 | -1.762 | 2 | 0.188 | 4 | S1 +0.254 / S2 -2.063 / S3 -8.842 / S4 -0.274 / S5 -0.245 | better | -0.793 | -1.066 | -0.488 | better |
| R-29 (b): winner vs persistence | M1 | M5 | test | 5 | 2367 | 4.112 | 3.958 | 0.155 | -0.23 | 0.312 | 3 | 0.625 | 1 | S1 -1.665 / S2 +2.383 / S3 +0.000 / S4 +0.036 / S5 +0.019 | not distinguishable | 0.007 | -0.128 | 0.068 | not distinguishable |
| reference: winner vs Adamo reproduction (Phase 1 test run, trained on train + validation, A-22) | M1 | R0 | test | 5 | 2367 | 4.112 | 6.895 | -2.783 | -3.231 | -2.21 | 0 | 0.062 | 5 | S1 -0.707 / S2 -2.723 / S3 -10.149 / S4 -0.124 / S5 -0.213 | better | -0.903 | -1.332 | -0.527 | better |
| model vs persistence | M2 | M5 | test | 5 | 2367 | 4.45 | 3.958 | 0.493 | 0.023 | 0.629 | 4 | 0.438 | 1 | S1 -1.471 / S2 +2.969 / S3 +0.909 / S4 +0.036 / S5 +0.019 | worse | 0.103 | -0.059 | 0.156 | not distinguishable |
| model vs persistence | M3 | M5 | test | 5 | 2367 | 4.338 | 3.958 | 0.381 | 0.023 | 0.566 | 7 | 1 | 2 | S1 -2.151 / S2 +4.017 / S3 +0.218 / S4 -0.286 / S5 +0.105 | worse | -0.034 | -0.248 | 0.123 | not distinguishable |
| model vs persistence | M4 | M5 | test | 5 | 2367 | 6.346 | 3.958 | 2.388 | 1.679 | 2.772 | 3 | 0.312 | 1 | S1 -1.920 / S2 +4.445 / S3 +8.842 / S4 +0.310 / S5 +0.264 | worse | 0.801 | 0.425 | 1.062 | worse |
| model vs persistence | M6 | M5 | test | 5 | 2367 | 4.22 | 3.958 | 0.262 | -0.182 | 0.459 | 7 | 1 | 3 | S1 -2.148 / S2 +3.421 / S3 +0.185 / S4 -0.143 / S5 -0.003 | not distinguishable | -0.051 | -0.233 | 0.073 | not distinguishable |
| model vs persistence | R0 | M5 | test | 5 | 2367 | 6.895 | 3.958 | 2.938 | 2.159 | 3.337 | 3 | 0.312 | 1 | S1 -0.958 / S2 +5.106 / S3 +10.149 / S4 +0.160 / S5 +0.232 | worse | 0.91 | 0.478 | 1.32 | worse |
| best Adamo vs reproduction | M4 | R0 | test | 5 | 2367 | 6.346 | 6.895 | -0.549 | -0.759 | -0.282 | 3 | 0.312 | 3 | S1 -0.961 / S2 -0.660 / S3 -1.306 / S4 +0.150 / S5 +0.032 | better | -0.109 | -0.305 | 0.015 | not distinguishable |
| R-29 (a): winner vs best Adamo | M1 | M4 | test_dry | 5 | 17300 | 9.219 | 26.07 | -16.85 | -18.44 | -15.88 | 0 | 0.062 | 5 | S1 -4.330 / S2 -10.636 / S3 -10.559 / S4 -18.712 / S5 -39.993 | better | -12.12 | -12.85 | -11.71 | better |
| R-29 (b): winner vs persistence | M1 | M5 | test_dry | 5 | 17300 | 9.219 | 1.112 | 8.107 | 8.061 | 8.224 | 2 | 0.188 | 1 | S1 +22.344 / S2 +17.271 / S3 +0.934 / S4 +0.079 / S5 -0.092 | worse | 14.93 | 14.84 | 15.15 | worse |
| reference: winner vs Adamo reproduction (Phase 1 test run, trained on train + validation, A-22) | M1 | R0 | test_dry | 5 | 17300 | 9.219 | 25.53 | -16.31 | -17.93 | -15.34 | 0 | 0.062 | 5 | S1 -1.932 / S2 -11.675 / S3 -10.607 / S4 -18.105 / S5 -39.226 | better | -11.7 | -12.53 | -11.31 | better |
| model vs persistence | M2 | M5 | test_dry | 5 | 17300 | 9.465 | 1.112 | 8.353 | 8.269 | 8.541 | 2 | 0.188 | 1 | S1 +20.420 / S2 +19.157 / S3 +2.202 / S4 +0.079 / S5 -0.092 | worse | 15.19 | 15.05 | 15.52 | worse |
| model vs persistence | M3 | M5 | test_dry | 5 | 17300 | 6.888 | 1.112 | 5.776 | 5.676 | 5.892 | 0 | 0.062 | 0 | S1 +10.109 / S2 +11.520 / S3 +0.120 / S4 +5.419 / S5 +1.714 | worse | 9.407 | 9.308 | 9.52 | worse |
| model vs persistence | M4 | M5 | test_dry | 5 | 17300 | 26.07 | 1.112 | 24.95 | 23.99 | 26.57 | 0 | 0.062 | 0 | S1 +26.674 / S2 +27.907 / S3 +11.493 / S4 +18.791 / S5 +39.901 | worse | 27.05 | 26.67 | 27.9 | worse |
| model vs persistence | M6 | M5 | test_dry | 5 | 17300 | 6.697 | 1.112 | 5.586 | 5.509 | 5.651 | 0 | 0.062 | 0 | S1 +15.124 / S2 +7.785 / S3 +1.495 / S4 +3.127 / S5 +0.398 | worse | 8.81 | 8.69 | 8.911 | worse |
| model vs persistence | R0 | M5 | test_dry | 5 | 17300 | 25.53 | 1.112 | 24.42 | 23.47 | 26.09 | 0 | 0.062 | 0 | S1 +24.276 / S2 +28.946 / S3 +11.541 / S4 +18.185 / S5 +39.133 | worse | 26.63 | 26.26 | 27.57 | worse |
| best Adamo vs reproduction | M4 | R0 | test_dry | 5 | 17300 | 26.07 | 25.53 | 0.537 | 0.355 | 0.703 | 5 | 0.625 | 2 | S1 +2.398 / S2 -1.039 / S3 -0.048 / S4 +0.606 / S5 +0.767 | worse | 0.422 | 0.154 | 0.599 | worse |

## Comparison with the paper's Table 3 (p. 11) — indicative only (different target, split, cleaning)

| sector | metric | paper_Table3_p11 | Adamo reproduction (R0) | adamo-type-xgb-timing (M4) | lasso-delta-F0 (M1) |
|---|---|---|---|---|---|
| 1 | MAE | 1.71 | 7.761 | 6.8 | 7.054 |
| 1 | R2 | 0.89 | -0.2 | 0.123 | 0.074 |
| 1 | F1_macro | 0.97 | 0.476 | 0.265 | 0.265 |
| 1 | Accuracy | 0.95 | 0.661 | 0.661 | 0.661 |
| 2 | MAE | 0.6 | 8.414 | 7.753 | 5.69 |
| 2 | R2 | 0.99 | -1.699 | -1.288 | -0.318 |
| 2 | F1_macro | 0.97 | 0.254 | 0.24 | 0.276 |
| 2 | Accuracy | 0.96 | 0.564 | 0.564 | 0.581 |
| 3 | MAE | 3.69 | 12.93 | 11.62 | 2.776 |
| 3 | R2 | 0.65 | -0.507 | -0.217 | 0.846 |
| 3 | F1_macro | 0.66 | 0.328 | 0.332 | 0.75 |
| 3 | Accuracy | 0.76 | 0.239 | 0.245 | 0.836 |
| 4 | MAE | 2.07 | 3.005 | 3.155 | 2.881 |
| 4 | R2 | 0.92 | 0.18 | 0.208 | 0.174 |
| 4 | F1_macro | 0.92 | 0.525 | 0.511 | 0.543 |
| 4 | Accuracy | 0.87 | 0.797 | 0.778 | 0.821 |
| 5 | MAE | 2.08 | 2.372 | 2.403 | 2.159 |
| 5 | R2 | 0.98 | 0.498 | 0.499 | 0.48 |
| 5 | F1_macro | 0.98 | 0.712 | 0.708 | 0.709 |
| 5 | Accuracy | 0.95 | 0.79 | 0.762 | 0.815 |

## Water-check status (validation-period check, D-27; borderline per D-32)

| model_id | model | sector | input | pdp_slope_per_L | pdp_rise_median_episode | threshold_vwc | measured_ci95 | status |
|---|---|---|---|---|---|---|---|---|
| M1 | lasso-delta-F0 | 1 | water_vol_to_24h | -0 | 0 | 0.5 | [0.029, 0.276] | fail |
| M1 | lasso-delta-F0 | 2 | water_vol_to_24h | -0 | 0 |  | [-0.012, 0.342] | cannot be checked |
| M1 | lasso-delta-F0 | 3 | water_vol_to_24h | -0 | 0 | 0.5 | [0.119, 0.530] | fail |
| M1 | lasso-delta-F0 | 4 | water_vol_to_24h | -0 | 0 | 0.5 | [0.023, 0.160] | fail |
| M1 | lasso-delta-F0 | 5 | water_vol_to_24h | -0 | 0 |  | [-0.205, 0.113] | cannot be checked |
| M2 | lasso-delta-F2 | 1 | water_vol_to_24h | 0.003 | 0.21 | 0.5 | [0.029, 0.276] | fail |
| M2 | lasso-delta-F2 | 2 | water_vol_to_24h | -0 | 0 |  | [-0.012, 0.342] | cannot be checked |
| M2 | lasso-delta-F2 | 3 | water_vol_to_24h | -0 | 0 | 0.5 | [0.119, 0.530] | fail |
| M2 | lasso-delta-F2 | 4 | water_vol_to_24h | -0 | 0 | 0.5 | [0.023, 0.160] | fail |
| M2 | lasso-delta-F2 | 5 | water_vol_to_24h | -0 | 0 |  | [-0.205, 0.113] | cannot be checked |
| M3 | lgbm-mono-delta-F0 | 1 | water_vol_to_24h | 0.003 | 1.015 | 0.5 | [0.029, 0.276] | pass |
| M3 | lgbm-mono-delta-F0 | 2 | water_vol_to_24h | 0.003 | 0.417 |  | [-0.012, 0.342] | cannot be checked |
| M3 | lgbm-mono-delta-F0 | 3 | water_vol_to_24h | 0.009 | 0.578 | 0.5 | [0.119, 0.530] | pass |
| M3 | lgbm-mono-delta-F0 | 4 | water_vol_to_24h | 0.005 | 2.499 | 0.5 | [0.023, 0.160] | pass |
| M3 | lgbm-mono-delta-F0 | 5 | water_vol_to_24h | -0 | 0 |  | [-0.205, 0.113] | cannot be checked |
| M4 | adamo-type-xgb-timing | 1 | water_vol_0_12h | 0.001 | 0.151 |  | [-0.012, 0.021] | cannot be checked |
| M4 | adamo-type-xgb-timing | 1 | water_vol_12_24h | 0 | 0.086 | 0.5 | [0.014, 0.091] | fail |
| M4 | adamo-type-xgb-timing | 2 | water_vol_0_12h | 0 | 0.117 |  | [0.000, 0.017] | cannot be checked |
| M4 | adamo-type-xgb-timing | 2 | water_vol_12_24h | 0.005 | 1.516 | 0.326 | [0.005, 0.057] | pass |
| M4 | adamo-type-xgb-timing | 3 | water_vol_0_12h | 0.016 | 0.75 |  | [-0.020, 0.198] | cannot be checked |
| M4 | adamo-type-xgb-timing | 3 | water_vol_12_24h | 0.015 | 0.656 | 0.5 | [0.004, 0.199] | pass |
| M4 | adamo-type-xgb-timing | 4 | water_vol_0_12h | 0.003 | 0.19 |  | [-0.057, 0.023] | cannot be checked |
| M4 | adamo-type-xgb-timing | 4 | water_vol_12_24h | 0.007 | 1.76 | 0.327 | [0.006, 0.071] | pass |
| M4 | adamo-type-xgb-timing | 5 | water_vol_0_12h | 0.004 | 0.044 |  | [-0.206, 0.000] | cannot be checked |
| M4 | adamo-type-xgb-timing | 5 | water_vol_12_24h | 0.036 | 0.367 |  | [-0.469, -0.039] | cannot be checked |
| M5 | persistence | 1 | water_vol_to_24h | -0 | 0 | 0.5 | [0.029, 0.276] | fail |
| M5 | persistence | 2 | water_vol_to_24h | -0 | 0 |  | [-0.012, 0.342] | cannot be checked |
| M5 | persistence | 3 | water_vol_to_24h | -0 | 0 | 0.5 | [0.119, 0.530] | fail |
| M5 | persistence | 4 | water_vol_to_24h | -0 | 0 | 0.5 | [0.023, 0.160] | fail |
| M5 | persistence | 5 | water_vol_to_24h | -0 | 0 |  | [-0.205, 0.113] | cannot be checked |
| M6 | hybrid-v2 | 1 | water_vol_0_12h | 0 | 0 |  | [-0.012, 0.021] | cannot be checked |
| M6 | hybrid-v2 | 1 | water_vol_12_24h | 0.011 | 0.719 | 0.5 | [0.014, 0.091] | pass |
| M6 | hybrid-v2 | 2 | water_vol_0_12h | 0 | 0.003 |  | [0.000, 0.017] | cannot be checked |
| M6 | hybrid-v2 | 2 | water_vol_12_24h | 0.008 | 0.388 | 0.326 | [0.005, 0.057] | pass |
| M6 | hybrid-v2 | 3 | water_vol_0_12h | 0.001 | 0.038 |  | [-0.020, 0.198] | cannot be checked |
| M6 | hybrid-v2 | 3 | water_vol_12_24h | 0.038 | 0.952 | 0.5 | [0.004, 0.199] | pass |
| M6 | hybrid-v2 | 4 | water_vol_0_12h | 0.003 | 0.085 |  | [-0.057, 0.023] | cannot be checked |
| M6 | hybrid-v2 | 4 | water_vol_12_24h | 0.022 | 0.559 | 0.327 | [0.006, 0.071] | pass |
| M6 | hybrid-v2 | 5 | water_vol_0_12h | 0.001 | 0.004 |  | [-0.206, 0.000] | cannot be checked |
| M6 | hybrid-v2 | 5 | water_vol_12_24h | 0.083 | 0.532 |  | [-0.469, -0.039] | cannot be checked |
| R0 | adamo-reproduction | 1 | water_vol_to_24h | 0.003 | 0.495 | 0.5 | [0.029, 0.276] | borderline (fail) |
| R0 | adamo-reproduction | 2 | water_vol_to_24h | 0.006 | 1.863 |  | [-0.012, 0.342] | cannot be checked |
| R0 | adamo-reproduction | 3 | water_vol_to_24h | 0.01 | 0.32 | 0.5 | [0.119, 0.530] | fail |
| R0 | adamo-reproduction | 4 | water_vol_to_24h | 0.004 | 1.475 | 0.5 | [0.023, 0.160] | pass |
| R0 | adamo-reproduction | 5 | water_vol_to_24h | 0.065 | 0.481 |  | [-0.205, 0.113] | cannot be checked |
