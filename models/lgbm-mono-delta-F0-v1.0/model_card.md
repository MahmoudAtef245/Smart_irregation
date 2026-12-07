# Model card: lgbm-mono-delta-F0 v1.0

| Field | Value |
|---|---|
| Name | `lgbm-mono-delta-F0` (M3) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | best decision-usable (not better than persistence on validation) |
| Algorithm / target / inputs | `lgbm_mono` / delta / F0 (15 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

LightGBM on Δ with a monotone (+1) constraint on the planned 24-h water, F0 inputs.

## Intended use

A 24-h moisture forecast whose response to the planned water is positive and of a plausible size where this can be checked (S1, S3, S4): the best decision-usable model (R-25, D-29). Candidate for the MILP of the paper, after further validation.

## Out-of-scope use

Use without a persistence fallback: it was **not better than persistence** on validation or test. Decisions in S2 and S5, where its water response cannot be checked. Timing of irrigation within the day: it sees only the 24-h total. Dry-down period.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 4.338 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6.568 | 0.023 | 8.282 | 0.12 | 13.05 | 21.28 | 0.297 | 0.34 | 0.666 | 189 |
| 2 | 7.325 | 0.07 | 8.953 | -0.814 | 23.4 | 33.93 | 7.252 | 0.261 | 0.573 | 117 |
| 3 | 2.994 | 0.151 | 4.922 | 0.827 | 3.765 | 21.91 | -0.982 | 0.718 | 0.806 | 134 |
| 4 | 2.559 | 0.051 | 4.093 | 0.376 | 3.448 | 14.73 | 1.333 | 0.565 | 0.853 | 960 |
| 5 | 2.245 | 0.011 | 4.259 | 0.488 | 3.643 | 23.9 | 1.143 | 0.709 | 0.806 | 967 |

**Proposal KPI** (FarmGuard-IS Stage 1 proposal: RMSE < 3 % VWC; data: real, public greenhouse dataset) [phase3_kpi]: in-season test **not met** (unweighted mean sector RMSE 6.102; pooled rows 5.002; sectors under 3: none). Dry-down: not met (7.385).

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.109 | 0.102 | 0.089 |
| 2 | 6.344 | 0.097 | -0.136 |
| 3 | 9.845 | 0.037 | -0.065 |
| 4 | 2.032 | 0.096 | -0.185 |
| 5 | 2.056 | 0.013 | 0.044 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 10.37 | 10.9 | 10.37 | 5406 |
| 2 | 11.71 | 11.83 | 11.71 | 7954 |
| 3 | 0.12 | 0.12 | -0.031 | 1 |
| 4 | 6.14 | 6.555 | 6.128 | 2623 |
| 5 | 6.101 | 7.515 | 6.08 | 1316 |

## Water check (R-25, D-27; borderline per D-32; post-refit and plausibility per R-39, D-37) [phase3_water_status, phase3_water_check_refit]

Two checks of the same rule. *Phase 2*: the training-split fit, PDP over validation rows. *Post-refit*: the saved Phase 3 model (train + validation), PDP over its own training rows; no test rows are read. *cannot be checked* = no significant positive measured effect at that lag in that sector. Response per litre: *window* = PDP rise to the median episode / its litres; *pulse* = the median-episode litres added to the most responsive input. *implausible* (R-39) = a non-checkable pair whose response exceeds the largest 95 % CI upper bound measured in any sector at that lag.

- **Phase 2:** pass: S1, S3, S4; cannot be checked: S2, S5.
- **Post-refit:** pass: S1, S3, S4; cannot be checked: S2, S5.
- **Implausible pairs:** none.
- **Relative to the sector's own 95 % CI upper bound** (R-39 note; non-checkable pairs whose response exceeds it): none.
- *Weakness of the R-39 rule:* the cross-sector maximum is set by S3, a potted, soilless sector with a different growing medium, so the limit is too loose for the soil sectors. The literal result is kept (not relabelled after seeing it).

| sector | input | status_phase2 | status_post_refit | threshold_vwc | measured_ci95 | slope_phase2 | rise_phase2 | slope_refit | rise_refit | response_window_per_L | response_pulse_per_L | plausibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | to_24h | pass | pass | 0.5 | [0.029, 0.276] | 0.0033 | 1.015 | 0.0033 | 1.143 | 0.0176 | 0.0086 | n/a (checkable) |
| 2 | to_24h | cannot be checked | cannot be checked |  | [-0.012, 0.342] | 0.0031 | 0.4172 | 0.0007 | 0.1588 | 0.0035 | 0.0014 | within measured range |
| 3 | to_24h | pass | pass | 0.5 | [0.119, 0.530] | 0.0092 | 0.5784 | 0.0133 | 0.6194 | 0.0245 | 0.0219 | n/a (checkable) |
| 4 | to_24h | pass | pass | 0.5 | [0.023, 0.160] | 0.0054 | 2.499 | 0.0061 | 2.064 | 0.0816 | 0.0205 | n/a (checkable) |
| 5 | to_24h | cannot be checked | cannot be checked |  | [-0.205, 0.113] | 0 | 0 | 0.0007 | 0.0067 | 0.001 | 0.0007 | within measured range |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +0.381 % VWC, 95 % CI [+0.023, +0.566], worse, lower MAE in 2 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

