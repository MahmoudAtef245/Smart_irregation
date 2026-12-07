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

**Proposal KPI** (FarmGuard-IS Stage 1 proposal: RMSE < 3 % VWC; data: real, public greenhouse dataset) [phase3_kpi]: in-season test **not met** (unweighted mean sector RMSE 8.036; pooled rows 5.997; sectors under 3: none). Dry-down: not met (26.412).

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

## Water check (R-25, D-27; borderline per D-32; post-refit and plausibility per R-39, D-37) [phase3_water_status, phase3_water_check_refit]

Two checks of the same rule. *Phase 2*: the training-split fit, PDP over validation rows. *Post-refit*: the saved Phase 3 model (train + validation), PDP over its own training rows; no test rows are read. *cannot be checked* = no significant positive measured effect at that lag in that sector. Response per litre: *window* = PDP rise to the median episode / its litres; *pulse* = the median-episode litres added to the most responsive input. *implausible* (R-39) = a non-checkable pair whose response exceeds the largest 95 % CI upper bound measured in any sector at that lag.

- **Phase 2:** pass: S2 (12_24h), S3 (12_24h), S4 (12_24h); fail: S1 (12_24h); cannot be checked: S1 (0_12h), S2 (0_12h), S3 (0_12h), S4 (0_12h), S5 (0_12h), S5 (12_24h).
- **Post-refit:** pass: S2 (12_24h), S3 (12_24h), S4 (12_24h); fail: S1 (12_24h); cannot be checked: S1 (0_12h), S2 (0_12h), S3 (0_12h), S4 (0_12h), S5 (0_12h), S5 (12_24h).
- **Implausible pairs:** none.
- **Relative to the sector's own 95 % CI upper bound** (R-39 note; non-checkable pairs whose response exceeds it): none.
- *Weakness of the R-39 rule:* the cross-sector maximum is set by S3, a potted, soilless sector with a different growing medium, so the limit is too loose for the soil sectors. The literal result is kept (not relabelled after seeing it).

| sector | input | status_phase2 | status_post_refit | threshold_vwc | measured_ci95 | slope_phase2 | rise_phase2 | slope_refit | rise_refit | response_window_per_L | response_pulse_per_L | plausibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0_12h | cannot be checked | cannot be checked |  | [-0.012, 0.021] | 0.0012 | 0.1512 | 0.0017 | 0.1394 | 0.0021 |  | within measured range |
| 1 | 12_24h | fail | fail | 0.5 | [0.014, 0.091] | 0.0001 | 0.0858 | 0.0007 | 0.2339 | 0.0036 | 0.0023 | n/a (checkable) |
| 2 | 0_12h | cannot be checked | cannot be checked |  | [0.000, 0.017] | 0.0003 | 0.1171 | 0.0006 | 0.0753 | 0.0016 |  | within measured range |
| 2 | 12_24h | pass | pass | 0.326 | [0.005, 0.057] | 0.0047 | 1.516 | 0.0018 | 1.094 | 0.024 | 0.0139 | n/a (checkable) |
| 3 | 0_12h | cannot be checked | cannot be checked |  | [-0.020, 0.198] | 0.0157 | 0.7495 | 0.0088 | 1.637 | 0.0647 |  | within measured range |
| 3 | 12_24h | pass | pass | 0.5 | [0.004, 0.199] | 0.0146 | 0.6564 | 0.0632 | 2.406 | 0.0951 | 0.0677 | n/a (checkable) |
| 4 | 0_12h | cannot be checked | cannot be checked |  | [-0.057, 0.023] | 0.0033 | 0.1896 | 0.002 | 0.2201 | 0.0087 |  | within measured range |
| 4 | 12_24h | pass | pass | 0.3265 | [0.006, 0.071] | 0.0075 | 1.76 | 0.0097 | 1.695 | 0.067 | 0.0365 | n/a (checkable) |
| 5 | 0_12h | cannot be checked | cannot be checked |  | [-0.206, 0.000] | 0.0038 | 0.0441 | 0.0035 | 0 | 0 |  | within measured range |
| 5 | 12_24h | cannot be checked | cannot be checked |  | [-0.469, -0.039] | 0.0357 | 0.3671 | 0.0341 | 0.4235 | 0.0662 | 0.0442 | within measured range |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +2.388 % VWC, 95 % CI [+1.679, +2.772], worse, lower MAE in 1 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

