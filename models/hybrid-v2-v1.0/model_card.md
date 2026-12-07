# Model card: hybrid-v2 v1.0

| Field | Value |
|---|---|
| Name | `hybrid-v2` (M6) |
| Version | 1.0 |
| Date | 2026-12-07 |
| Role (frozen, R-30/R-31) | reported, no role (R-31) |
| Algorithm / target / inputs | `hybrid_v2` / delta / F0_h (39 inputs, `features.json`) |
| Output | Soil moisture at t + 24 h (% VWC), one model per sector |
| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), `features.json`, `params.json`, config copies |

## What it is

Hybrid v2 (D-24): a and g tuned on the training inner folds; T from the training-period response curve.

## Intended use

**Reported, no role (R-31).** Shows the physics-guided approach on test data: y(t) + a · Σ_k wh_k · exp(−(23.5 − k)/T) + g(other inputs), with the response shape T measured from irrigation events.

## Out-of-scope use

It holds no selection role and cannot replace one (R-31). Not better than persistence. Dry-down period.

## Training data

Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows per sector: S1 1039, S2 650, S3 396, S4 5298, S5 5361.

## Evaluation data

In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run (phase_tag `phase3`, `reports/test_log.csv`).

## Metrics

**In-season test** (unweighted mean MAE over sectors 4.220 % VWC; persistence 3.958) [phase3_metrics_by_sector]:

| sector | MAE | MAE_seed_std | RMSE | R2 | MAPE_pct | max_abs_err | bias | F1_macro | Accuracy | n |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6.571 | 0 | 8.133 | 0.152 | 12.92 | 18.96 | -0.457 | 0.466 | 0.698 | 189 |
| 2 | 6.729 | 0 | 8.427 | -0.607 | 21.38 | 31.81 | 6.436 | 0.286 | 0.581 | 117 |
| 3 | 2.961 | 0 | 4.677 | 0.844 | 3.758 | 18.66 | 0.988 | 0.583 | 0.828 | 134 |
| 4 | 2.702 | 0 | 4.312 | 0.307 | 3.643 | 16.57 | 1.356 | 0.529 | 0.807 | 960 |
| 5 | 2.136 | 0 | 4.163 | 0.511 | 3.454 | 23.86 | 0.949 | 0.723 | 0.815 | 967 |

**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:

| sector | MAE_mean | MAE_std | skill |
|---|---|---|---|
| 1 | 7.166 | 0 | 0.082 |
| 2 | 6.937 | 0 | -0.242 |
| 3 | 11.06 | 0 | -0.197 |
| 4 | 1.615 | 0 | 0.059 |
| 5 | 2.144 | 0 | 0.003 |

**Dry-down test** (robustness only):

| sector | MAE | RMSE | bias | n |
|---|---|---|---|---|
| 1 | 15.39 | 16.08 | 15.39 | 5406 |
| 2 | 7.973 | 8.335 | 7.967 | 7954 |
| 3 | 1.495 | 1.495 | 1.495 | 1 |
| 4 | 3.848 | 3.901 | 3.834 | 2623 |
| 5 | 4.786 | 6.441 | 4.753 | 1316 |

## Water check (R-25, D-27; borderline per D-32) [phase3_water_status]

Validation-period check of the training-split fit. *cannot be checked* = no significant measured effect at that lag in that sector.

| sector | input | status | pdp_slope_per_L | pdp_rise_median_episode | threshold_vwc | measured_ci95 |
|---|---|---|---|---|---|---|
| 1 | 0_12h | cannot be checked | 0 | 0 |  | [-0.012, 0.021] |
| 1 | 12_24h | pass | 0.0111 | 0.7186 | 0.5 | [0.014, 0.091] |
| 2 | 0_12h | cannot be checked | 0.0001 | 0.0029 |  | [0.000, 0.017] |
| 2 | 12_24h | pass | 0.0085 | 0.3878 | 0.326 | [0.005, 0.057] |
| 3 | 0_12h | cannot be checked | 0.0015 | 0.0377 |  | [-0.020, 0.198] |
| 3 | 12_24h | pass | 0.0376 | 0.9524 | 0.5 | [0.004, 0.199] |
| 4 | 0_12h | cannot be checked | 0.0034 | 0.085 |  | [-0.057, 0.023] |
| 4 | 12_24h | pass | 0.0221 | 0.5593 | 0.3265 | [0.006, 0.071] |
| 5 | 0_12h | cannot be checked | 0.0006 | 0.004 |  | [-0.206, 0.000] |
| 5 | 12_24h | cannot be checked | 0.0831 | 0.5318 |  | [-0.469, -0.039] |

## Limitations

- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).
- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.
- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.
- In-season test vs persistence: MAE difference +0.262 % VWC, 95 % CI [-0.182, +0.459], not distinguishable, lower MAE in 3 of 5 sectors (`reports/tables/phase3_comparisons.csv`).
- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on irrigated periods only.

