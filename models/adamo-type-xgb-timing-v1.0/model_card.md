# Model card: adamo-type-xgb-timing v1.0

| Field | Value |
|---|---|
| Name | `adamo-type-xgb-timing` (M4) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | best Adamo: Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build |
| Algorithm / target / inputs | `xgb_mono` / level / F0_wt (16 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

XGBoost on the moisture level with monotone (+1) constraints on planned water in 0–12 h and 12–24 h, F0 inputs otherwise, tuned with the Stage-A budget (20 trials).

## Intended use

**Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build** (R-30). Reference for the comparison with the paper's method (verdict (a)).

## Out-of-scope use

Production use: it is clearly worse than persistence on validation and test. Dry-down period.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 6.346 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6.8 | 0.005 | 8.269 | 0.123 | 13.44 | 20.36 | -0.133 | 0.265 | 0.661 | 189 |
| 2 | 7.753 | 0.146 | 10.05 | -1.288 | 26.28 | 31.15 | 7.689 | 0.24 | 0.564 | 117 |
| 3 | 11.62 | 0.794 | 13.03 | -0.217 | 12.7 | 27.67 | -10.84 | 0.332 | 0.245 | 134 |
| 4 | 3.155 | 0.095 | 4.61 | 0.208 | 4.255 | 13.9 | 1.636 | 0.511 | 0.778 | 960 |
| 5 | 2.403 | 0.017 | 4.215 | 0.499 | 3.918 | 22.75 | 1.153 | 0.708 | 0.762 | 967 |

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.21 | 0.024 | 0.076 |
| 2 | 6.497 | 0.1 | -0.164 |
| 3 | 16.45 | 0.251 | -0.78 |
| 4 | 2.237 | 0.2 | -0.304 |
| 5 | 2.077 | 0.018 | 0.034 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 26.94 | 27.12 | 26.94 | 5406 |
| 2 | 28.09 | 28.16 | 28.09 | 7954 |
| 3 | 11.49 | 11.49 | -11.49 | 1 |
| 4 | 19.51 | 20.14 | 19.51 | 2623 |
| 5 | 44.29 | 45.15 | 44.29 | 1316 |

## Water check (R-25, D-27; borderline per D-32) [phase3_water_status]

Validation-period check of the training-split fit. *cannot be checked* = no significant measured effect at that lag in that sector.

| sector | input | status | pdp_slope_per_L | pdp_rise_median_episode | threshold_vwc | measured_ci95 |
|---|---|---|---|---|---|---|
| 1 | 0_12h | cannot be checked | 0.0012 | 0.1512 |  | [-0.012, 0.021] |
| 1 | 12_24h | fail | 0.0001 | 0.0858 | 0.5 | [0.014, 0.091] |
| 2 | 0_12h | cannot be checked | 0.0003 | 0.1171 |  | [0.000, 0.017] |
| 2 | 12_24h | pass | 0.0047 | 1.516 | 0.326 | [0.005, 0.057] |
| 3 | 0_12h | cannot be checked | 0.0157 | 0.7495 |  | [-0.020, 0.198] |
| 3 | 12_24h | pass | 0.0146 | 0.6564 | 0.5 | [0.004, 0.199] |
| 4 | 0_12h | cannot be checked | 0.0033 | 0.1896 |  | [-0.057, 0.023] |
| 4 | 12_24h | pass | 0.0075 | 1.76 | 0.3265 | [0.006, 0.071] |
| 5 | 0_12h | cannot be checked | 0.0038 | 0.0441 |  | [-0.206, 0.000] |
| 5 | 12_24h | cannot be checked | 0.0357 | 0.3671 |  | [-0.469, -0.039] |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +2.388 % VWC, 95 % CI [+1.679, +2.772], worse, lower MAE in 1 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

