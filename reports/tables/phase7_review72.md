# Reviewer requests after step 7.2 (requested after results; descriptive only)

## 6. D: step 7.2 (Kaggle) vs Phase 4 L0 ET-level-F1 (laptop)

| sector | tasks | identical | same_params | max_abs_dp |
|---|---|---|---|---|
| 1 | 25 | 4 | 13 | 2.029 |
| 2 | 25 | 8 | 11 | 2.14 |
| 3 | 25 | 25 | 16 | 0 |
| 4 | 25 | 13 | 10 | 1.664 |
| 5 | 25 | 18 | 16 | 4.624 |

Overall: 68/125 tasks identical; max |Δp| = 4.6236 % VWC.

| sector | metric | Phase 4 (laptop) | step 7.2 (Kaggle) | step 7.2 − Phase 4 | published (Table 3, p. 11) |
|---|---|---|---|---|---|
| 1 | F1_macro | 0.9592 | 0.9583 | -0.0009 | 0.97 |
| 1 | Accuracy | 0.9618 | 0.9611 | -0.0006 | 0.95 |
| 1 | MAE | 0.7999 | 0.8054 | 0.0055 | 1.71 |
| 1 | R2 | 0.9788 | 0.9789 | 0.0001 | 0.89 |
| 2 | F1_macro | 0.8922 | 0.8931 | 0.001 | 0.97 |
| 2 | Accuracy | 0.9528 | 0.9537 | 0.0009 | 0.96 |
| 2 | MAE | 0.5146 | 0.5148 | 0.0002 | 0.6 |
| 2 | R2 | 0.984 | 0.9839 | -0.0001 | 0.99 |
| 3 | F1_macro | 0.7251 | 0.7251 | 0 | 0.66 |
| 3 | Accuracy | 0.8297 | 0.8297 | 0 | 0.76 |
| 3 | MAE | 2.764 | 2.764 | 0 | 3.69 |
| 3 | R2 | 0.867 | 0.867 | 0 | 0.65 |
| 4 | F1_macro | 0.8156 | 0.8164 | 0.0008 | 0.92 |
| 4 | Accuracy | 0.9052 | 0.9057 | 0.0005 | 0.87 |
| 4 | MAE | 1.318 | 1.319 | 0.0013 | 2.07 |
| 4 | R2 | 0.9459 | 0.9459 | -0 | 0.92 |
| 5 | F1_macro | 0.9736 | 0.9739 | 0.0003 | 0.98 |
| 5 | Accuracy | 0.9721 | 0.9725 | 0.0004 | 0.95 |
| 5 | MAE | 1.369 | 1.346 | -0.0239 | 2.08 |
| 5 | R2 | 0.984 | 0.9847 | 0.0006 | 0.98 |

## a. E against the paper, every Table 3 cell

| sector | metric | published (Table 3, p. 11) | E = et_mono-level-F1 (mean ± SD, 5 seeds) | seed range | − published | outcome (wins and ties separated) |
|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.97 | 0.961 ± 0.004 | 0.955 to 0.965 | -0.009 | NOT better |
| 1 | Accuracy | 0.95 | 0.964 ± 0.004 | 0.958 to 0.968 | +0.014 | WIN (better at 2 d.p.) |
| 1 | MAE | 1.71 | 0.751 ± 0.114 | 0.650 to 0.928 | -0.959 | WIN (better at 2 d.p.) |
| 1 | R2 | 0.89 | 0.983 ± 0.007 | 0.976 to 0.990 | +0.093 | WIN (better at 2 d.p.) |
| 2 | F1_macro | 0.97 | 0.922 ± 0.008 | 0.911 to 0.932 | -0.048 | NOT better |
| 2 | Accuracy | 0.96 | 0.960 ± 0.003 | 0.956 to 0.965 | +0.000 | better, but equal at 2 d.p. (tie at the paper's precision) |
| 2 | MAE | 0.6 | 0.503 ± 0.015 | 0.488 to 0.527 | -0.097 | WIN (better at 2 d.p.) |
| 2 | R2 | 0.99 | 0.986 ± 0.001 | 0.985 to 0.986 | -0.004 | not better, equal at 2 d.p. (tie at the paper's precision) |
| 3 | F1_macro | 0.66 | 0.710 ± 0.010 | 0.701 to 0.724 | +0.050 | WIN (better at 2 d.p.) |
| 3 | Accuracy | 0.76 | 0.818 ± 0.007 | 0.811 to 0.829 | +0.058 | WIN (better at 2 d.p.) |
| 3 | MAE | 3.69 | 3.091 ± 0.162 | 2.905 to 3.304 | -0.599 | WIN (better at 2 d.p.) |
| 3 | R2 | 0.65 | 0.847 ± 0.020 | 0.823 to 0.875 | +0.197 | WIN (better at 2 d.p.) |
| 4 | F1_macro | 0.92 | 0.824 ± 0.005 | 0.817 to 0.831 | -0.096 | NOT better |
| 4 | Accuracy | 0.87 | 0.916 ± 0.004 | 0.911 to 0.921 | +0.046 | WIN (better at 2 d.p.) |
| 4 | MAE | 2.07 | 1.309 ± 0.044 | 1.257 to 1.357 | -0.761 | WIN (better at 2 d.p.) |
| 4 | R2 | 0.92 | 0.946 ± 0.002 | 0.944 to 0.950 | +0.026 | WIN (better at 2 d.p.) |
| 5 | F1_macro | 0.98 | 0.970 ± 0.005 | 0.963 to 0.975 | -0.010 | NOT better |
| 5 | Accuracy | 0.95 | 0.969 ± 0.005 | 0.962 to 0.973 | +0.019 | WIN (better at 2 d.p.) |
| 5 | MAE | 2.08 | 1.384 ± 0.130 | 1.215 to 1.504 | -0.696 | WIN (better at 2 d.p.) |
| 5 | R2 | 0.98 | 0.984 ± 0.006 | 0.979 to 0.991 | +0.004 | better, but equal at 2 d.p. (tie at the paper's precision) |

## b. E vs A, cell by cell over 25 (seed, fold) pairs

A = the paper's architecture (XGBoost, monotone on water, the paper's F0 inputs) **tuned with our search space** (Phase 4 zoo, 30 Optuna trials, nested CV); it is not the authors' unpublished hyperparameters. The untuned reproduction with XGBoost defaults is R.

| sector | metric | E mean | A mean (paper architecture, our search space) | E − A (mean over pairs) | pairs | E better in pairs | equal |
|---|---|---|---|---|---|---|---|
| 1 | F1_macro | 0.9615 | 0.9377 | 0.0238 | 25 | 20/25 | 0 |
| 1 | Accuracy | 0.9641 | 0.9524 | 0.0116 | 25 | 19/25 | 0 |
| 1 | MAE | 0.7512 | 1.137 | -0.3861 | 25 | 25/25 | 0 |
| 1 | R2 | 0.9831 | 0.9631 | 0.02 | 25 | 25/25 | 0 |
| 2 | F1_macro | 0.9216 | 0.8774 | 0.0442 | 25 | 16/25 | 1 |
| 2 | Accuracy | 0.9604 | 0.9327 | 0.0277 | 25 | 19/25 | 1 |
| 2 | MAE | 0.503 | 0.7507 | -0.2477 | 25 | 25/25 | 0 |
| 2 | R2 | 0.9856 | 0.9758 | 0.0098 | 25 | 24/25 | 0 |
| 3 | F1_macro | 0.7104 | 0.5952 | 0.1151 | 25 | 25/25 | 0 |
| 3 | Accuracy | 0.8178 | 0.6994 | 0.1184 | 25 | 25/25 | 0 |
| 3 | MAE | 3.091 | 5.183 | -2.091 | 25 | 25/25 | 0 |
| 3 | R2 | 0.8469 | 0.5783 | 0.2686 | 25 | 25/25 | 0 |
| 4 | F1_macro | 0.8242 | 0.6667 | 0.1575 | 25 | 25/25 | 0 |
| 4 | Accuracy | 0.916 | 0.8131 | 0.1029 | 25 | 25/25 | 0 |
| 4 | MAE | 1.309 | 1.842 | -0.5333 | 25 | 24/25 | 0 |
| 4 | R2 | 0.9461 | 0.9153 | 0.0308 | 25 | 24/25 | 0 |
| 5 | F1_macro | 0.9704 | 0.9388 | 0.0317 | 25 | 22/25 | 0 |
| 5 | Accuracy | 0.9686 | 0.9353 | 0.0333 | 25 | 22/25 | 0 |
| 5 | MAE | 1.384 | 1.856 | -0.4722 | 25 | 22/25 | 0 |
| 5 | R2 | 0.9843 | 0.984 | 0.0004 | 25 | 21/25 | 0 |

## c. True class rows per outer test fold (S2, S3, S4; min and max over 5 seeds × 5 folds)

| sector | Danger min | Danger max | Stress min | Stress max | Optimal min | Optimal max | Excess min | Excess max | Saturation min | Saturation max | test rows min | test rows max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1307 | 1631 | 229 | 432 | 587 | 674 | 0 | 0 | 0 | 0 | 2211 | 2646 |
| 3 | 0 | 0 | 0 | 8 | 115 | 135 | 40 | 60 | 42 | 47 | 201 | 241 |
| 4 | 0 | 0 | 1372 | 1841 | 871 | 1032 | 140 | 151 | 0 | 13 | 2389 | 2889 |

Every fold: `phase7_3a_class_counts.csv`.

## Table 3 cells at the paper's precision (reviewer rule 2026-12-12)

Each cell: mean rounded to 2 d.p. vs the printed value → win / tie / loss; "better, unrounded" = the strict comparison of the unrounded mean (the earlier count).

| config | wins (2 d.p.) | ties (2 d.p.) | losses (2 d.p.) | better, unrounded | cells |
|---|---|---|---|---|---|
| A | 4 | 3 | 13 | 6 | 20 |
| B | 13 | 3 | 4 | 14 | 20 |
| C | 5 | 1 | 14 | 6 | 20 |
| D | 13 | 1 | 6 | 14 | 20 |
| E | 13 | 3 | 4 | 15 | 20 |
| F | 12 | 3 | 5 | 13 | 20 |

Per cell: `phase7_ablation_win_tie_loss_cells.csv`.

## Rare classes: are they in the training folds? (S4 Saturation, S3 Stress)

| sector | class | seed | fold | config | algorithm | features | class rows in test fold | class rows in training folds | training max of target (% VWC) | class threshold | prediction max on this test fold | prediction outside training range | rows predicted in the class | of which truly in the class | training min of target (% VWC) | prediction min on this test fold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | Saturation | 42 | 3 | A | xgb_mono | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.63 | False | 0 | 0 |  |  |
| 4 | Saturation | 42 | 3 | B | xgb_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.02 | False | 0 | 0 |  |  |
| 4 | Saturation | 42 | 3 | C | et | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.86 | False | 0 | 0 |  |  |
| 4 | Saturation | 42 | 3 | D | et | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.88 | False | 0 | 0 |  |  |
| 4 | Saturation | 42 | 3 | E | et_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.96 | False | 0 | 0 |  |  |
| 4 | Saturation | 42 | 3 | F | xgb | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.11 | False | 0 | 0 |  |  |
| 4 | Saturation | 43 | 3 | A | xgb_mono | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 95.83 | True | 5 | 0 |  |  |
| 4 | Saturation | 43 | 3 | B | xgb_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.02 | False | 0 | 0 |  |  |
| 4 | Saturation | 43 | 3 | C | et | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.94 | False | 0 | 0 |  |  |
| 4 | Saturation | 43 | 3 | D | et | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.86 | False | 0 | 0 |  |  |
| 4 | Saturation | 43 | 3 | E | et_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93 | False | 0 | 0 |  |  |
| 4 | Saturation | 43 | 3 | F | xgb | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.87 | False | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | A | xgb_mono | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 94.84 | True | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | B | xgb_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 94.19 | False | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | C | et | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.52 | False | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | D | et | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.28 | False | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | E | et_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.29 | False | 0 | 0 |  |  |
| 4 | Saturation | 44 | 3 | F | xgb | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 94.11 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | A | xgb_mono | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 94.46 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | B | xgb_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 94.08 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | C | et | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.45 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | D | et | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.27 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | E | et_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.16 | False | 0 | 0 |  |  |
| 4 | Saturation | 45 | 3 | F | xgb | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 95.59 | True | 4 | 0 |  |  |
| 4 | Saturation | 46 | 3 | A | xgb_mono | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.92 | False | 0 | 0 |  |  |
| 4 | Saturation | 46 | 3 | B | xgb_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.49 | False | 0 | 0 |  |  |
| 4 | Saturation | 46 | 3 | C | et | F0 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.77 | False | 0 | 0 |  |  |
| 4 | Saturation | 46 | 3 | D | et | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.06 | False | 0 | 0 |  |  |
| 4 | Saturation | 46 | 3 | E | et_mono | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 93.03 | False | 0 | 0 |  |  |
| 4 | Saturation | 46 | 3 | F | xgb | F1 | 13 | 0 | 94.64 | Saturation ≥ SP = 95.0 | 92.47 | False | 0 | 0 |  |  |
| 3 | Stress | 42 | 3 | A | xgb_mono | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.19 |
| 3 | Stress | 42 | 3 | B | xgb_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.67 |
| 3 | Stress | 42 | 3 | C | et | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.4 |
| 3 | Stress | 42 | 3 | D | et | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.81 |
| 3 | Stress | 42 | 3 | E | et_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.75 |
| 3 | Stress | 42 | 3 | F | xgb | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 62.36 |
| 3 | Stress | 43 | 3 | A | xgb_mono | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.69 |
| 3 | Stress | 43 | 3 | B | xgb_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.03 |
| 3 | Stress | 43 | 3 | C | et | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.43 |
| 3 | Stress | 43 | 3 | D | et | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.11 |
| 3 | Stress | 43 | 3 | E | et_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.42 |
| 3 | Stress | 43 | 3 | F | xgb | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.47 |
| 3 | Stress | 44 | 3 | A | xgb_mono | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 61.81 |
| 3 | Stress | 44 | 3 | B | xgb_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.6 |
| 3 | Stress | 44 | 3 | C | et | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.59 |
| 3 | Stress | 44 | 3 | D | et | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.48 |
| 3 | Stress | 44 | 3 | E | et_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.48 |
| 3 | Stress | 44 | 3 | F | xgb | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.27 |
| 3 | Stress | 45 | 3 | A | xgb_mono | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.35 |
| 3 | Stress | 45 | 3 | B | xgb_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.35 |
| 3 | Stress | 45 | 3 | C | et | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.71 |
| 3 | Stress | 45 | 3 | D | et | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.33 |
| 3 | Stress | 45 | 3 | E | et_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.49 |
| 3 | Stress | 45 | 3 | F | xgb | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 64.8 |
| 3 | Stress | 46 | 3 | A | xgb_mono | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.07 |
| 3 | Stress | 46 | 3 | B | xgb_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.63 |
| 3 | Stress | 46 | 3 | C | et | F0 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.12 |
| 3 | Stress | 46 | 3 | D | et | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.65 |
| 3 | Stress | 46 | 3 | E | et_mono | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 65.9 |
| 3 | Stress | 46 | 3 | F | xgb | F1 | 8 | 0 |  | Stress < MADP = 60.0 |  | False | 0 | 0 | 61.55 | 63.21 |

**S3 Stress:** the training folds hold 0 rows of the class in every seed (training min 61.55 % VWC; Stress < MADP = 60.0).  
A (xgb_mono): prediction min 61.81–64.69; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
B (xgb_mono): prediction min 63.63–65.35; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
C (et): prediction min 64.43–65.59; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
D (et): prediction min 64.81–65.65; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
E (et_mono): prediction min 65.42–65.90; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
F (xgb): prediction min 62.36–65.27; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.

**S4 Saturation:** the training folds hold 0 rows of the class in every seed (training max 94.64 % VWC; Saturation ≥ SP = 95.0).  
A (xgb_mono): prediction max 92.63–95.84; outside the training range in 2/5 seeds; 5 rows predicted in the class, 0 correct.  
B (xgb_mono): prediction max 92.49–94.19; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
C (et): prediction max 92.77–93.52; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
D (et): prediction max 92.86–93.28; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
E (et_mono): prediction max 92.96–93.29; outside the training range in 0/5 seeds; 0 rows predicted in the class, 0 correct.  
F (xgb): prediction max 92.47–95.59; outside the training range in 1/5 seeds; 4 rows predicted in the class, 0 correct.

**Conclusion.** No configuration predicts a single true row of these blocks (0 correct). The Extra Trees configurations never leave the training range (0 cases), as expected, since their predictions are averages of training targets. The XGBoost configurations leave it in 3 of 30 (configuration, seed) cases and then predict 9 rows in the class, all wrong. With no training row of the class, the models do not learn where the class is; the missed block is a data limitation, consistent with the class shares below.

Class shares of the target (`00_class_distribution_vs_paper.csv`, %; S4 paper values read with the swap of P7-D22: Excess 5.0, Saturation 4.9):

| sector | source | Stress | Saturation |
|---|---|---|---|
| 3 | dataset (all rows) | 0.7 | 20.2 |
| 3 | paper Fig. 5 (p. 10) | 16.8 | 32.2 |
| 4 | dataset (all rows) | 58.1 | 0.1 |
| 4 | paper Fig. 5 (p. 10) | 49.6 | 5 |
