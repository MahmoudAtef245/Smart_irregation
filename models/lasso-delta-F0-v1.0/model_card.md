# Model card: lasso-delta-F0 v1.0

| Field | Value |
|---|---|
| Name | `lasso-delta-F0` (M1) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | overall winner; best MILP-embeddable |
| Algorithm / target / inputs | `lasso` / delta / F0 (15 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

A lasso on the 24-h change Δ = y(t + 24 h) − y(t), returned as y(t) + Δ̂. **In S3, S4 and S5 every coefficient is zero: the model is persistence plus a constant drift** (the intercepts below). In S1 and S2 it keeps a negative weight on the current moisture (mean reversion) and, in S1, small weather terms.

## Intended use

Forecast of soil moisture 24 h ahead (% VWC) per greenhouse sector, as a statistical reference for monitoring and for checking other models. Selected as the overall winner and best MILP-embeddable model on validation (D-21, D-29).

## Out-of-scope use

**Deciding irrigation amounts.** Its weight on the planned water is exactly zero in every sector, so an optimiser would see no benefit from irrigating. Not for open fields, other crops or other probes without retraining. Not for the post-season dry-down.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 4.112 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7.054 | 0 | 8.499 | 0.074 | 13.99 | 20.85 | -0.058 | 0.265 | 0.661 | 189 |
| 2 | 5.69 | 0 | 7.633 | -0.318 | 19.4 | 29.89 | 5.556 | 0.276 | 0.581 | 117 |
| 3 | 2.776 | 0 | 4.64 | 0.846 | 3.436 | 18.07 | -0.17 | 0.75 | 0.836 | 134 |
| 4 | 2.881 | 0 | 4.71 | 0.174 | 3.862 | 21.08 | 1.589 | 0.543 | 0.821 | 960 |
| 5 | 2.159 | 0 | 4.291 | 0.48 | 3.485 | 24.91 | 0.953 | 0.709 | 0.815 | 967 |

**Proposal KPI** (FarmGuard-IS Stage 1 proposal: RMSE < 3 % VWC; data: real, public greenhouse dataset) [phase3_kpi]: in-season test **not met** (unweighted mean sector RMSE 5.954; pooled rows 5.137; sectors under 3: none). Dry-down: not met (9.652).

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.294 | 0 | 0.065 |
| 2 | 4.821 | 0 | 0.137 |
| 3 | 9.294 | 0 | -0.006 |
| 4 | 1.722 | 0 | -0.004 |
| 5 | 2.168 | 0 | -0.008 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 22.61 | 22.64 | 22.61 | 5406 |
| 2 | 17.46 | 17.5 | 17.46 | 7954 |
| 3 | 0.934 | 0.934 | 0.934 | 1 |
| 4 | 0.801 | 1.104 | 0.768 | 2623 |
| 5 | 4.295 | 6.083 | 4.258 | 1316 |

## Coefficients of the saved models

| sector | alpha | intercept = drift when all weights are 0 (% VWC per 24 h) | non-zero standardised weights | weight on planned water |
|---|---|---|---|---|
| 1 | 0.54 | 0.729 | soil_moisture -6.498; weather_temp +0.111; weather_radiation +0.171; soil_temperature_0-7cm +0.212 | 0 |
| 2 | 1.942 | -0.534 | soil_moisture -4.681 | 0 |
| 3 | 5.67 | 0.934 | none (persistence + drift) | 0 |
| 4 | 5.67 | 0.08 | none (persistence + drift) | 0 |
| 5 | 5.67 | -0.093 | none (persistence + drift) | 0 |

## Water check (R-25, D-27; borderline per D-32; post-refit and plausibility per R-39, D-37) [phase3_water_status, phase3_water_check_refit]

Two checks of the same rule. *Phase 2*: the training-split fit, PDP over validation rows. *Post-refit*: the saved Phase 3 model (train + validation), PDP over its own training rows; no test rows are read. *cannot be checked* = no significant positive measured effect at that lag in that sector. Response per litre: *window* = PDP rise to the median episode / its litres; *pulse* = the median-episode litres added to the most responsive input. *implausible* (R-39) = a non-checkable pair whose response exceeds the largest 95 % CI upper bound measured in any sector at that lag.

- **Phase 2:** fail: S1, S3, S4; cannot be checked: S2, S5.
- **Post-refit:** fail: S1, S3, S4; cannot be checked: S2, S5.
- **Implausible pairs:** none.
- **Relative to the sector's own 95 % CI upper bound** (R-39 note; non-checkable pairs whose response exceeds it): none.
- *Weakness of the R-39 rule:* the cross-sector maximum is set by S3, a potted, soilless sector with a different growing medium, so the limit is too loose for the soil sectors. The literal result is kept (not relabelled after seeing it).

| sector | input | status_phase2 | status_post_refit | threshold_vwc | measured_ci95 | slope_phase2 | rise_phase2 | slope_refit | rise_refit | response_window_per_L | response_pulse_per_L | plausibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | to_24h | fail | fail | 0.5 | [0.029, 0.276] | 0 | 0 | 0 | 0 | 0 | 0 | n/a (checkable) |
| 2 | to_24h | cannot be checked | cannot be checked |  | [-0.012, 0.342] | 0 | 0 | 0 | 0 | 0 | 0 | within measured range |
| 3 | to_24h | fail | fail | 0.5 | [0.119, 0.530] | 0 | 0 | 0 | 0 | 0 | 0 | n/a (checkable) |
| 4 | to_24h | fail | fail | 0.5 | [0.023, 0.160] | 0 | 0 | 0 | 0 | 0 | 0 | n/a (checkable) |
| 5 | to_24h | cannot be checked | cannot be checked |  | [-0.205, 0.113] | 0 | 0 | 0 | 0 | 0 | 0 | within measured range |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +0.155 % VWC, 95 % CI [-0.230, +0.312], not distinguishable, lower MAE in 1 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

