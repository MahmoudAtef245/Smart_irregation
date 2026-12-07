# Model card: persistence v1.0

| Field | Value |
|---|---|
| Name | `persistence` (M5) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | naive baseline |
| Algorithm / target / inputs | `persistence` / level / F0 (15 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

ŷ(t + 24 h) = y(t). No parameters.

## Intended use

Naive baseline: the moisture in 24 h equals the moisture now. The floor every model must beat.

## Out-of-scope use

Any decision: it ignores the planned water by construction.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 3.958 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 8.72 | 0 | 11.1 | -0.58 | 17.07 | 27 | 0.36 | 0.394 | 0.571 | 189 |
| 2 | 3.308 | 0 | 4.87 | 0.463 | 10.54 | 26 | 0.812 | 0.575 | 0.632 | 117 |
| 3 | 2.776 | 0 | 4.766 | 0.838 | 3.483 | 19 | -1.104 | 0.75 | 0.836 | 134 |
| 4 | 2.845 | 0 | 4.684 | 0.183 | 3.811 | 21 | 1.509 | 0.543 | 0.821 | 960 |
| 5 | 2.14 | 0 | 4.312 | 0.475 | 3.457 | 25 | 1.046 | 0.711 | 0.807 | 967 |

**Proposal KPI** (FarmGuard-IS Stage 1 proposal: RMSE < 3 % VWC; data: real, public greenhouse dataset) [phase3_kpi]: in-season test **not met** (unweighted mean sector RMSE 5.946; pooled rows 5.366; sectors under 3: none). Dry-down: met (1.748).

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.803 | 0 | 0 |
| 2 | 5.583 | 0 | 0 |
| 3 | 9.24 | 0 | 0 |
| 4 | 1.715 | 0 | 0 |
| 5 | 2.151 | 0 | 0 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 0.262 | 0.865 | 0.139 | 5406 |
| 2 | 0.187 | 0.675 | 0.097 | 7954 |
| 3 | 0 | 0 | 0 | 1 |
| 4 | 0.721 | 1.05 | 0.688 | 2623 |
| 5 | 4.388 | 6.148 | 4.351 | 1316 |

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
- It ignores the planned water, so it cannot rank irrigation options.
- On the dry-down, where moisture changes little, it is far better than the trained models in most sectors, but not in S5 (dry-down table above and `phase3_metrics_by_sector`).

