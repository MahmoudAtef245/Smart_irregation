# Model card: lasso-delta-F2 v1.0

| Field | Value |
|---|---|
| Name | `lasso-delta-F2` (M2) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | best deployable |
| Algorithm / target / inputs | `lasso` / delta / F2 (33 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

A lasso on Δ with the deployable F2 inputs. In S4 and S5 all coefficients are zero (persistence plus drift). The refit on train + validation gives S1 and S3 a positive weight on the planned water; both water checks are shown below (Phase 2 fit, D-27; post-refit, D-37).

## Intended use

The same forecast using only inputs an AquaGuard node can supply (F2: moisture, air temperature, humidity, rain, pressure and wind forecasts, radiation, soil temperature, clock, controller water and past-only engineered features). Best deployable model on validation (D-21).

## Out-of-scope use

**Deciding irrigation amounts**: it fails the water check in S1, S3 and S4 on the training-split fit, and in S1 and S4 after the refit (S3 passes after the refit; table below). Open fields, other crops or probes without retraining; the dry-down period.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 4.450 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7.249 | 0 | 8.644 | 0.042 | 14.72 | 22.81 | 1.25 | 0.265 | 0.661 | 189 |
| 2 | 6.277 | 0 | 8.347 | -0.576 | 21.45 | 30.95 | 6.153 | 0.261 | 0.573 | 117 |
| 3 | 3.685 | 0 | 5.167 | 0.809 | 4.482 | 24.87 | -1.952 | 0.691 | 0.761 | 134 |
| 4 | 2.881 | 0 | 4.71 | 0.174 | 3.862 | 21.08 | 1.589 | 0.543 | 0.821 | 960 |
| 5 | 2.159 | 0 | 4.291 | 0.48 | 3.485 | 24.91 | 0.953 | 0.709 | 0.815 | 967 |

**Proposal KPI** (FarmGuard-IS Stage 1 proposal: RMSE < 3 % VWC; data: real, public greenhouse dataset) [phase3_kpi]: in-season test **not met** (unweighted mean sector RMSE 6.232; pooled rows 5.238; sectors under 3: none). Dry-down: not met (9.922).

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.379 | 0 | 0.054 |
| 2 | 5.634 | 0 | -0.009 |
| 3 | 9.353 | 0 | -0.012 |
| 4 | 1.722 | 0 | -0.004 |
| 5 | 2.168 | 0 | -0.008 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 20.68 | 20.81 | 20.68 | 5406 |
| 2 | 19.34 | 19.41 | 19.34 | 7954 |
| 3 | 2.202 | 2.202 | -2.202 | 1 |
| 4 | 0.801 | 1.104 | 0.768 | 2623 |
| 5 | 4.295 | 6.083 | 4.258 | 1316 |

## Coefficients of the saved models

| sector | alpha | intercept = drift when all weights are 0 (% VWC per 24 h) | non-zero standardised weights | weight on planned water |
|---|---|---|---|---|
| 1 | 0.17 | 0.729 | soil_moisture -7.525; weather_humidity +0.088; weather_radiation +0.619; soil_temperature_7-18cm +0.194; water_vol_to_24h +0.234; sm_lag_3h +0.377; sm_lag_6h +0.028; sm_diff_1h -0.093; sm_diff_6h -0.103; sm_diff_24h -0.031; sm_mean_6h +1.245; sm_trend_6h +0.348; hour_cos -0.280; doy_sin -1.037; radiation_mean_24h -1.256 | 0.234 |
| 2 | 0.525 | -0.534 | soil_moisture -5.261; water_vol_past_4h -0.089; sm_diff_1h -0.849; sm_diff_6h -0.395; sm_diff_24h -0.637; hour_sin -0.181; hour_cos -0.587; doy_cos +0.095 | 0 |
| 3 | 2.142 | 0.934 | soil_moisture -1.842; water_vol_to_24h +1.559; water_vol_past_24h +0.097 | 1.559 |
| 4 | 4.717 | 0.08 | none (persistence + drift) | 0 |
| 5 | 4.554 | -0.093 | none (persistence + drift) | 0 |

## Water check (R-25, D-27; borderline per D-32; post-refit and plausibility per R-39, D-37) [phase3_water_status, phase3_water_check_refit]

Two checks of the same rule. *Phase 2*: the training-split fit, PDP over validation rows. *Post-refit*: the saved Phase 3 model (train + validation), PDP over its own training rows; no test rows are read. *cannot be checked* = no significant positive measured effect at that lag in that sector. Response per litre: *window* = PDP rise to the median episode / its litres; *pulse* = the median-episode litres added to the most responsive input. *implausible* (R-39) = a non-checkable pair whose response exceeds the largest 95 % CI upper bound measured in any sector at that lag.

- **Phase 2:** fail: S1, S3, S4; cannot be checked: S2, S5.
- **Post-refit:** pass: S3; fail: S1, S4; cannot be checked: S2, S5.
- **Implausible pairs:** none.
- **Relative to the sector's own 95 % CI upper bound** (R-39 note; non-checkable pairs whose response exceeds it): none.
- *Weakness of the R-39 rule:* the cross-sector maximum is set by S3, a potted, soilless sector with a different growing medium, so the limit is too loose for the soil sectors. The literal result is kept (not relabelled after seeing it).

| sector | input | status_phase2 | status_post_refit | threshold_vwc | measured_ci95 | slope_phase2 | rise_phase2 | slope_refit | rise_refit | response_window_per_L | response_pulse_per_L | plausibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | to_24h | fail | fail | 0.5 | [0.029, 0.276] | 0.0032 | 0.2099 | 0.0025 | 0.1596 | 0.0025 | 0.0025 | n/a (checkable) |
| 2 | to_24h | cannot be checked | cannot be checked |  | [-0.012, 0.342] | 0 | 0 | 0 | 0 | 0 | 0 | within measured range |
| 3 | to_24h | fail | pass | 0.5 | [0.119, 0.530] | 0 | 0 | 0.0297 | 0.7513 | 0.0297 | 0.0297 | n/a (checkable) |
| 4 | to_24h | fail | fail | 0.5 | [0.023, 0.160] | 0 | 0 | 0 | 0 | 0 | 0 | n/a (checkable) |
| 5 | to_24h | cannot be checked | cannot be checked |  | [-0.205, 0.113] | 0 | 0 | 0 | 0 | 0 | 0 | within measured range |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +0.493 % VWC, 95 % CI [+0.023, +0.629], worse, lower MAE in 1 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

