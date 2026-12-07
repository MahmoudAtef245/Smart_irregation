# Phase 1 report: reproducing Adamo et al. (2026) and moving to the corrected protocol

> **R-08: Adamo's f_s is a regressor.** It is an XGBoost regression of soil moisture (p. 8, Sec. 4.3: "training f_s as a regressor rather than a classifier is a structural requirement of the EDML paradigm").
> - MAE and R² are computed on the continuous prediction against the target.
> - F1-macro and Accuracy are computed after mapping both the prediction and the target to the five Table-2 classes (left-closed intervals, A-08).
> - **Primary metric: MAE (% VWC) on Track M** (D-07).

Every number below comes from `reports/results.csv` or `reports/test_log.csv`, through the generated tables in `reports/tables/`; the source table is named in brackets. Paper numbers are cited with page and table.

## 1. What Phase 1 does

- **Track R** (R-01) uses the published preprocessed files as they are, the published row-window target `target_mean_24h`, and the paper's 3-day StratifiedGroupKFold (R-07, A-06). It is used **only** to reproduce Table 3.
- **Track M** uses:
  - the corrected data: the true clock-time 24-h target (R-02), the fault rule (R-04), pH/EC error codes set to missing (R-05), and S5 at 0.4 L/min (R-10);
  - the option-C chronological split (R-03).
  
  All later comparisons and the final verdict use Track M only.
- **The ladder** (R-11) changes one thing per step, so each loss of accuracy can be attributed. Adamo and persistence are run at every level.

| Level | Data / target | Evaluation |
|---|---|---|
| L0 | Track R, published row-window mean | paper CV (5 folds × 5 seeds), next to Table 3 |
| L1 | Track R, published row-window mean | same CV, training rows **purged** (A-12) |
| L2 | Track M, moisture at t + 24 h | purged CV |
| L3 | Track M, moisture at t + 24 h | option-C split: fit on train, score on validation |
| Test | Track M | Adamo fitted once on train + validation (A-22), scored once on the in-season test and once on the dry-down test |

Adamo's model: per-sector `XGBRegressor` with xgboost defaults (n_estimators 100, max_depth 6, learning_rate 0.3) and `monotone_constraints = +1` on `water_vol_to_24h` (p. 10; A-05). Inputs are F0, the 15 features of Fig. 7 (A-02).

## 2. Track M data

### 2.1 Source and row counts [phase1_trackM_rowcounts]
- The merged layer gives 32,713 valid 24-h pairs; the published layer gives 30,786. **Merged was chosen** (R-02, D-09).
- Final rows per sector:

| Sector | Readings | After fault rule | With a 24-h target | Of which exactly 24 h | Final rows | In season | Dry-down |
|---|---|---|---|---|---|---|---|
| 1 | 10,743 | 7,953 | 6,666 | 5,858 | 6,666 | 1,260 | 5,406 |
| 2 | 10,475 | 10,346 | 8,729 | 7,954 | 8,729 | 775 | 7,954 |
| 3 | 10,100 | 1,413 | 536 | 308 | 536 | 535 | 1 |
| 4 | 10,922 | 10,371 | 9,020 | 8,126 | 9,020 | 6,397 | 2,623 |
| 5 | 12,166 | 9,066 | 7,762 | 6,315 | 7,762 | 6,446 | 1,316 |

Most S1 and S2 rows come from the post-season dry-down: 5,406 of 6,666 in S1 and 7,954 of 8,729 in S2. The in-season samples of S1, S2 and S3 are small.

### 2.2 Fault rule (R-04, A-19) [phase1_fault_counts, phase1_fault_floor_justification]
- **Steps, in order:**
  1. Range [0, 115], then cap at 100 (paper, p. 9).
  2. Values ≤ 0 are faults.
  3. Values below a floor of 5 % VWC are faults.
  4. The paper's spike filter (centred median of 9, threshold 15).
  5. Isolated drop: a fall of more than 10 points that recovers to within 5 points within 2 bins.
  6. Trailing flatline.
- **Fixed before training.** The rule was fixed before any model was trained (the step-order fix is D-11). It applies to all five sectors.
- **Flagged readings** are used neither as inputs nor as targets. Targets are never imputed.
- **Floor justification:** in the three reference mineral-soil sectors, the 0.1 % quantile of positive readings is 9 (S1), 7 (S2) and 41 (S4), so a floor of 5 removes no plausible reading there.

| Sector | Flagged / readings | Out of range | ≤ 0 | Below floor | Spike | Isolated drop | Flatline tail |
|---|---|---|---|---|---|---|---|
| 1 | 2,790 / 10,743 | 2,584 | 1 | 0 | 151 | 14 | 40 |
| 2 | 129 / 10,475 | 3 | 1 | 1 | 74 | 15 | 35 |
| 3 | 8,687 / 10,100 | 48 | 8,538 | 0 | 89 | 1 | 11 |
| 4 | 551 / 10,922 | 5 | 3 | 0 | 132 | 24 | 387 |
| 5 | 3,100 / 12,166 | 243 | 555 | 958 | 1,221 | 12 | 111 |

Figure: `reports/figures/phase1_fault_rule.png` shows every reading per sector, coloured by flag.
- The S5 spike count is large because of a **sawtooth artefact**: from June to August, readings alternate between about 70 % and about 97 % VWC. The spike filter removes the 97 % band.
- S5 also has a short **February plateau at 10 % VWC**. The rule keeps these readings (A-19), but none of them has a reading 24 h later, so none of them enters Track M.

### 2.3 Is the dataset's EC bulk EC from the moisture probe? (R-06) [phase1_ec_check]
Yes. Between 90.4 % and 94.7 % of moisture readings have an EC reading from the same probe within 1 s, so both come from the same measurement packet. EC also tracks moisture closely:

| Sector | Pearson EC vs moisture (same bin) | Spearman |
|---|---|---|
| 1 | 0.934 | 0.970 |
| 2 | 0.950 | 0.945 |
| 3 | 0.084 | 0.087 |
| 4 | 0.554 | 0.602 |
| 5 | 0.937 | 0.867 |

In S1, S2 and S5 the EC signal is almost a second copy of the moisture reading (bulk EC rises with water content). This explains why EC is the top SHAP feature in the paper's Fig. 7 (p. 12) without implying any salinity effect. S3 is a soilless pot, where the relation breaks down.

### 2.4 Track M inputs, availability and feature sets [phase1_trackM_inputs; configs/features.yaml]
**Timing convention (A-18).**
- Bin t covers [t, t + 10 min), and the decision is taken at τ = t + 10 min.
- Every input is known at τ, with one exception: `water_vol_to_24h`, the planned litres in (τ, τ + 24 h]. That exception is the decision variable allowed by R-09.
- Weather is lagged by 1 h because ERA5 is hourly and interpolated (A-14).

| Input | Construction | Available at | AquaGuard node |
|---|---|---|---|
| soil_moisture | cleaned probe reading in bin t | τ | yes (root-zone weighted 10/30/60 cm, A-16) |
| ec | probe EC in bin t; error codes → missing | τ | no (F2+EC only) |
| ph | probe pH in bin t; error codes → missing | τ | no |
| weather_temp / humidity / rain / radiation | ERA5 value of bin t − 60 min | hour ≤ t | yes (node sensors) |
| weather_pressure, weather_wind_speed | ERA5 value of bin t − 60 min | hour ≤ t | **forecast only** (OpenWeatherMap, 3-h steps) |
| soil_temperature_0-7cm | ERA5, t − 60 min | hour ≤ t | no (node probe at 30 cm) |
| soil_temperature_7-18cm | ERA5 7–28 cm band, t − 60 min | hour ≤ t | yes (stands in for the 30-cm probe) |
| quarter, day_period | calendar of t | τ | yes |
| water_vol_past_4h | litres in bins t − 23 … t | τ | yes (controller) |
| water_vol_to_24h | **planned** litres in bins t + 1 … t + 144 | decision at τ | yes (it is the decision) |

**Feature sets** (`configs/features.yaml`):
- **F0** = the 15 paper features.
- **F2** (deployable, no EC) = F0 without `ec`, `ph` and `soil_temperature_0-7cm` (12 inputs; pressure and wind come from the forecast feed).
- **F2+EC** = F2 + `ec`.

This replaces the provisional F2 in DATA_AUDIT §7.

## 3. Reproduction of Table 3 (L0): an approximate reproduction [phase1_reproduction]

Main comparison (R-22): for each seed, the CV mean is the mean of its 5 fold scores. The table gives the mean ± std of these 5 seed-level CV means. The pooled out-of-fold values reported at Checkpoint 1 are still in `phase1_reproduction.md`; they differ by at most 0.14 in F1 and 0.07 in R².

| Sector | Metric | Paper (Table 3, p. 11) | Ours: mean ± std of 5 seed-level CV means | Difference % |
|---|---|---|---|---|
| 1 | MAE | 1.71 | 1.192 ± 0.212 | −30.3 |
| 1 | R² | 0.89 | 0.957 ± 0.018 | +7.6 |
| 1 | F1-macro | 0.97 | 0.914 ± 0.008 | −5.8 |
| 1 | Accuracy | 0.95 | 0.925 ± 0.010 | −2.6 |
| 2 | MAE | 0.60 | 0.765 ± 0.013 | +27.4 |
| 2 | R² | 0.99 | 0.970 ± 0.001 | −2.0 |
| 2 | F1-macro | 0.97 | 0.890 ± 0.007 | −8.3 |
| 2 | Accuracy | 0.96 | 0.943 ± 0.005 | −1.7 |
| 3 | MAE | 3.69 | 5.231 ± 0.406 | +41.8 |
| 3 | R² | 0.65 | 0.510 ± 0.091 | −21.6 |
| 3 | F1-macro | 0.66 | 0.584 ± 0.023 | −11.6 |
| 3 | Accuracy | 0.76 | 0.701 ± 0.009 | −7.8 |
| 4 | MAE | 2.07 | 1.764 ± 0.055 | −14.8 |
| 4 | R² | 0.92 | 0.905 ± 0.003 | −1.6 |
| 4 | F1-macro | 0.92 | 0.725 ± 0.022 | −21.1 |
| 4 | Accuracy | 0.87 | 0.846 ± 0.008 | −2.8 |
| 5 | MAE | 2.08 | 1.958 ± 0.068 | −5.9 |
| 5 | R² | 0.98 | 0.977 ± 0.003 | −0.3 |
| 5 | F1-macro | 0.98 | 0.943 ± 0.002 | −3.8 |
| 5 | Accuracy | 0.95 | 0.939 ± 0.002 | −1.1 |

**Verdict: an approximate reproduction. No bug is suspected.**
- Sector 5 is within 6 % on all four metrics.
- Accuracy is within 8 % everywhere.
- R² is within 8 % everywhere except S3 (−21.6 %).
- The paper does not state its hyperparameters, seed, fold assignment or score aggregation (A-05 … A-07).
- Secondary note: 19 of the 20 paper values fall inside the range of our 25 individual fold scores [phase1_L0_fold_spread]. The exception is S4 F1-macro (fold range 0.444–0.864).

**Causes common to all sectors:**
1. **Training data not published** (wording updated 2026-12-07 after R-48: both public record versions are byte-identical to our copy, so this is not a version difference). The published files are not the data behind Table 3. The authors' code no longer regenerates them, and their class mix differs from Fig. 5 (p. 10) by up to 21.7 percentage points (DATA_AUDIT §0, §5).
2. **Hyperparameters.** The paper does not state them; we use xgboost defaults (A-05). The monotone constraint *is* stated (p. 10, §4.4.1).
3. **Fold assignment and aggregation.** Not stated in the paper (A-06, A-07).

**Per sector, where the gap is above 10 %:**
- **S1, MAE −30 % (ours lower).**
  - Ours is better than the paper, not worse.
  - The S1 class mix differs from Fig. 5: Danger 19.5 % vs 11.0 %, and no Excess vs 7.7 %. More rows sit on the easy dry plateau.
  - The seed spread is ± 0.212 MAE, and individual folds range from 0.641 to 3.056.
- **S2, MAE +27 %.**
  - The absolute gap is 0.165 % VWC on a very small MAE.
  - R², F1 and Accuracy are within 8.3 %.
- **S3, MAE +42 %, R² −22 %, F1 −12 %.**
  - Only 1,118 rows, covering 5.9 % of the sector's time span (DATA_AUDIT §3).
  - This is the largest class-mix difference: Stress 0.7 % here vs 16.8 % in Fig. 5, and Optimal 55.7 % vs 34.0 %.
  - Macro-F1 averages over up to 4 classes, one of which has 8 rows [phase1_f1_variants].
  - The seed spread is ± 0.406 MAE and ± 0.091 R².
- **S4, MAE −15 % (ours lower); F1-macro −21 % (Accuracy −2.8 %).**
  - S4 has only 13 Saturation rows (0.1 %), against 5.0 % in Fig. 5. A class with almost no rows gets an F1 near 0, and macro-F1 averages it in.
  - No common F1 definition reaches 0.92 [phase1_f1_variants]. This is a data-version difference, not a metric bug.

Phase 0 named R² as the main reproduction metric, because the paper selected its model on R² (p. 10). By R², only S3 misses the 10 % band.

## 4. The ladder L0 → L3 [phase1_ladder; figure phase1_ladder_mae.png]

MAE in % VWC. L0–L2 are pooled out-of-fold predictions, mean over 5 seeds. L3 is the validation split.

| Sector | L0 Adamo | L0 persist. | L1 Adamo | L2 Adamo | L2 persist. | L3 Adamo | L3 persist. |
|---|---|---|---|---|---|---|---|
| 1 | 1.195 | 3.304 | 2.017 | 2.160 | **1.812** | **7.014** | 7.803 |
| 2 | 0.752 | 1.938 | 0.940 | 0.934 | **0.776** | 7.416 | **5.583** |
| 3 | 5.225 | 13.272 | 9.377 | 7.148 | **6.123** | 15.850 | **9.240** |
| 4 | 1.755 | 3.190 | 2.278 | 3.137 | **2.521** | 2.282 | **1.715** |
| 5 | 1.940 | 4.040 | 2.653 | 4.194 | **3.587** | 2.536 | **2.151** |
| all (pooled rows) | 1.516 | 3.349 | 2.149 | 2.666 | **2.223** | 3.863 | **3.030** |

The L1 persistence values equal L0, because the target is the same and persistence is not trained. The full table, with RMSE, R², F1, Accuracy and n, is in `reports/tables/phase1_ladder.md`.

What each step shows:
- **L0 → L1 (purging only).**
  - Adamo's pooled MAE rises from 1.516 to 2.149.
  - S3 rises from 5.225 to 9.377. Purging removes 77 % of S3's training rows, because its row windows span up to 678 h (DATA_AUDIT §8).
  - So part of the L0 score comes from target windows that reach into the training folds. This is the leakage flagged at Checkpoint 0.
- **L1 → L2 (true 24-h target, corrected data).**
  - **Persistence becomes better than Adamo on MAE in every sector.**
  - With a point target 24 h ahead, "no change" is very hard to beat on the dry plateaus.
  - Adamo still has lower RMSE than persistence in S1 (4.397 vs 4.863) and S2 (2.481 vs 2.869). It makes fewer large errors but more small ones.
- **L2 → L3 (chronological split).**
  - Errors rise in S1, S2 and S3, whose in-season training sets are small (845, 527 and 267 rows) and whose validation periods differ from training (later in the season).
  - At L3, **Adamo beats persistence only in S1** (7.014 vs 7.803). On RMSE it also beats persistence in S5 (3.540 vs 3.840).

**The floor to beat in Phase 2 is persistence as well as Adamo.** On Track M validation, Adamo is worse than doing nothing in 4 of 5 sectors.

## 5. R² in season vs with the dry tail included [phase1_r2_season]

R² of L0 Adamo (published target, paper CV):

| Sector | Adamo: all rows | Adamo: in-season | Adamo: dry-down | Persistence: all rows | Persistence: in-season (R-23) |
|---|---|---|---|---|---|
| 1 | 0.958 | 0.111 | 0.673 | 0.821 | −3.008 |
| 2 | 0.970 | 0.501 | 0.973 | 0.897 | −0.687 |
| 3 | 0.575 | 0.575 | n/a (no dry rows) | −1.317 | −1.317 |
| 4 | 0.909 | 0.480 | 0.509 | 0.767 | −0.572 |
| 5 | 0.983 | 0.548 | 0.834 | 0.943 | −1.365 |

At L0 the target is the published row-window **mean** of the next 144 rows, so persistence (the current reading) is a poor predictor inside the season, where moisture swings with each irrigation. With the true 24-h point target (L2), persistence's in-season R² is −0.543 / −0.292 / 0.717 / 0.234 / 0.438, against Adamo's −0.147 / 0.073 / 0.695 / 0.340 / 0.562 [phase1_r2_season]. Persistence still wins on MAE at L2 because it is exact on the many unchanged rows. Adamo has the higher in-season R² in S1, S2, S4 and S5, because it makes fewer large errors.

The hypothesis from Checkpoint 0 is confirmed: **most of the paper-style R² comes from separating the irrigated season from the dry plateau.** Inside the irrigation season, the period in which the MILP actually allocates water, R² falls to between 0.111 and 0.548. This is why R² is reported but not used as the primary metric (D-07).

## 6. Split (option C) [phase1_split, phase1_events_per_split]

- S1, S2, S4 and S5 use 70/15/15 within each sector's season (up to its last validated event + 24 h; A-20). There is a 24-h gap at each cut.
- **S3 needed 50/25/25.** At 70/15/15 its test set saw 1 event, and at 60/20/20 it saw 2 [phase1_events_per_split_all_attempts]. S3 was not dropped.
- Cut dates are in `data/splits/trackM_split.json`; row assignments are in `data/splits/trackM_split_assignments.csv`.

Rows and events seen by rows, as defined in A-21 (≥ 3 required in validation and test):

| Sector | Ratios | Train rows | Val rows (events) | Test rows (events) | Dry-down test rows |
|---|---|---|---|---|---|
| 1 | 70/15/15 | 845 | 157 (8) | 189 (6) | 5,406 |
| 2 | 70/15/15 | 527 | 108 (43) | 117 (79) | 7,954 |
| 3 | 50/25/25 | 267 | 129 (14) | 134 (4) | 1 |
| 4 | 70/15/15 | 4,339 | 821 (10) | 960 (6) | 2,623 |
| 5 | 70/15/15 | 4,389 | 849 (7) | 967 (7) | 1,316 |

**Pooled-model exclusion** (R-03) [phase1_pooled_exclusion]. Training rows removed when every sector's windows ± 24 h are excluded:

| Sector | Train rows | Excluded, strict (val + test + dry-down windows) | Excluded, in-season only (val + test windows) |
|---|---|---|---|
| 1 | 845 | 810 | 810 |
| 2 | 527 | 74 | 74 |
| 3 | 267 | 0 | 0 |
| 4 | 4,339 | 3,987 | 1,303 |
| 5 | 4,389 | 3,112 | 810 |
| all | 10,367 | **7,983 (77 %)** | **2,997 (29 %)** |

The sectors' seasons overlap in calendar time. S1 and S2 validation and test fall in May–July, which is the middle of S4 and S5 training, and the S1/S2 dry-down tail (late July–September) covers the S4/S5 August training. The choice is put to the reviewer (Q1 in REVIEW_PACKET).

## 7. The single Phase-1 test evaluation of Adamo [test_log.csv, phase_tag phase1_adamo]

Adamo was trained on train + validation (A-22, seed 42) and evaluated **once** (2026-12-07 15:23, commit 422d91e). A second call was refused by the guard (D-12). Persistence was not evaluated on test; rule 2 keeps it for Phase 3.

| Sector | In-season test MAE | RMSE | R² | Bias | n | Dry-down test MAE | Bias | n |
|---|---|---|---|---|---|---|---|---|
| 1 | 7.761 | 9.672 | −0.200 | −2.133 | 189 | 24.538 | +24.538 | 5,406 |
| 2 | 8.414 | 10.921 | −1.699 | +8.087 | 117 | 29.133 | +29.133 | 7,954 |
| 3 | 12.925 | 14.517 | −0.507 | −11.751 | 134 | 11.541 | −11.541 | 1 |
| 4 | 3.005 | 4.692 | 0.180 | +1.502 | 960 | 18.906 | +18.906 | 2,623 |
| 5 | 2.372 | 4.217 | 0.498 | +1.081 | 967 | 43.521 | +43.521 | 1,316 |
| all | 3.955 | 6.441 | 0.750 | +0.615 | 2,367 | 27.240 | +27.239 | 17,300 |

- **In season**, the test errors are in the same range as the L3 validation errors (test vs validation MAE: S1 7.761 vs 7.014, S2 8.414 vs 7.416, S3 12.925 vs 15.850, S4 3.005 vs 2.282, S5 2.372 vs 2.536).
- **Dry-down:** bias equals MAE in S1, S2, S4 and S5, so **every** prediction is too high.
  - Training contains in-season rows only.
  - A tree ensemble cannot predict below the targets it has seen, so it cannot follow the soil down to the post-season plateaus of S1 and S2 or the steep September drying of S5 (visible in `phase1_fault_rule.png`).
- This is a structural limit of tree models outside the training range. It matters for deployment (a season end, a pump failure), so Phase 2 will report the dry-down test for every candidate, but never select on it.

## 8. Water-response partial dependence (R-09) [phase1_water_pdp; figure phase1_water_pdp.png]

Mean predicted moisture as `water_vol_to_24h` is swept from 0 to the training maximum, with all other inputs left at their observed values (up to 2,000 rows per sector).

| Track | Sector | Adamo (monotone) at 0 L → at max | Non-decreasing | Unconstrained XGBoost: largest fall along the curve |
|---|---|---|---|---|
| M | 1 | 50.86 → 55.12 (max 368.5 L) | yes | 1.687 |
| M | 2 | 47.99 → 50.53 (538.9 L) | yes | 1.940 |
| M | 3 | 83.95 → 85.10 (173.1 L) | yes | 0.772 |
| M | 4 | 79.83 → 86.45 (509.3 L) | yes | 1.621 |
| M | 5 | 68.62 → 70.73 (44.0 L) | yes | 0.387 |

- **The required check passes.** Adamo's curve never goes down in any sector or track.
- **The response is small.** A full day's maximum irrigation moves predicted moisture by 1.15 to 6.62 points (Track M).
- **The unconstrained diagnostic model has falling curves in all 10 panels.** The worst is Track R S3, with a fall of 13.75.
  - This is the confounding found at Checkpoint 0: irrigation was triggered by falling moisture, so in the data "more water" goes with "drier soil".
  - The monotone constraint hides this rather than removing it. The model can still learn little or no water effect, as the flat S3 curve after about 40 L shows.
- Phase 2 adds monotone-constrained XGBoost, LightGBM and HistGradientBoosting (R-09).

## 9. What this means for Phase 2

1. On Track M, persistence beats Adamo on validation MAE in 4 of 5 sectors. A winner must beat **both**, and the report will show both.
2. **Past-only dynamics** (F1 features: moisture lags, rate of change, time since the last irrigation) are the obvious lever. Adamo's F0 inputs have no moisture history at all.
3. The in-season samples of S1, S2 and S3 are small: 845, 527 and 267 training rows. Pooled models (variant B) could help, but they depend on the exclusion rule (Q1).
4. Extrapolating the dry-down is outside what trees can do. Linear models and ReLU MLPs (also MILP-embeddable) may behave differently there. This will be reported, never selected on.
