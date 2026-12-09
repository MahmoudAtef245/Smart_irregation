# Per-sector Extra Trees models with past-data features for a moving-window soil-moisture target on a public multi-sector irrigation dataset

*FarmGuard-IS (AquaGuard Egypt), machine-learning component. Methods-and-results document for the supervisor (P-09, 2026-12-09). Every number comes from the recorded Phase 4 results (tag `v1.1-trackR`) through `src/evaluation/p09_reports.py`. Nothing was trained or tuned for this document. Figures that need a fitted model use refits with recorded hyperparameters, labelled as such.*

## Abstract

**Data.** The study uses a public dataset from a five-sector precision-irrigation trial (February–September 2025). It contains soil moisture, irrigation-actuator logs and reanalysis weather at 10-min resolution.

**Target.** For every row i of each sector's published preprocessed file, we predict the dataset's published target: the mean soil moisture over rows i to i+143 of that file (% VWC).

**Model.** One Extra Trees regressor per sector, called ET-level-F1. Its inputs are the 15 published input columns plus 21 features computed from past values only.

**Tuning and evaluation.**
- Hyperparameters are tuned by nested cross-validation with Optuna (30 trials).
- Performance is estimated with the dataset's source-paper protocol: grouped 5-fold cross-validation over 3-day blocks, stratified on agronomic moisture class, repeated with 5 seeds.

**Results.**
- Averaged over the five sectors (unweighted), MAE is 1.353 ± 0.082 % VWC and R² is 0.952 ± 0.006 (mean ± std over seeds).
- Per sector, MAE ranges from 0.515 (sector 2) to 2.764 % VWC (sector 3).
- Class-level F1-macro ranges from 0.725 (sector 3) to 0.974 (sector 5).

**Caveats.**
- These are cross-validation estimates, not held-out test results.
- The grouped CV lets target windows of neighbouring blocks overlap, so the estimates are optimistic.
- The model takes the planned irrigation volume over the target window as an input.

## 1 Introduction

**Why the target matters for irrigation.** Irrigation scheduling under limited water needs a model of how soil moisture responds to the state of the field and to the water that will be applied. Adamo et al. (2026) published a five-sector field dataset with that purpose. It comes with a preprocessed table per sector in which every row carries:
- the current sensor and weather state;
- the water applied recently;
- the water planned for the coming window;
- a moving-window mean of future soil moisture.

That table makes a per-sector regression model of the moisture response possible.

**What this document covers.** We describe a per-sector Extra Trees model, ET-level-F1, trained on these published tables. It adds features that summarise the recent history of moisture, irrigation, clock and weather. We report its accuracy under the dataset's source-paper evaluation protocol, with the same figure types as the source paper for the prediction model.

**Scope.** The work is part of FarmGuard-IS, the smart-irrigation component of AquaGuard Egypt. Its aim here is a documented, reproducible baseline model on a public dataset. It makes no claim about field deployment.

## 2 Dataset

**Source.** Adamo, Colizzi, Dimauro, Guerriero and Lomonte (2026), Mendeley Data, V2, doi: 10.17632/c837v6p8ph.2, licence CC BY 4.0. It is associated with Adamo et al. (2026), *Smart Agricultural Technology* 15, 102558.
- **Site.** In the record's words: a farm in Arnesano (Lecce, Italy), February–September 2025.
- **Sectors.** Five irrigation sectors: open-field tomato ×2, potted tomato, zucchini and blueberry.
- **Weather.** The weather and soil-temperature columns come from the Open-Meteo historical API (ERA5 reanalysis), not from sensors on site.
- **Files used.** We use the published preprocessed files (`02_processed_data/preprocessed/dataset_zone_{1..5}_preprocessed.csv`) **unchanged**. Their SHA-256 checksums equal both public versions of the record (31 of 31 files). Derived features are written to separate files.

**Sampling and size.** The files are on a 10-min grid, with gaps where the source authors' cleaning removed readings. Per sector:

<!-- BEGIN dataset -->
| sector | rows | first row | last row | % rows where row i+144 is exactly 24 h later | median span to row i+144 (h) | 90th percentile span (h) |
|---|---|---|---|---|---|---|
| S1 | 9531 | 2025-02-28 15:00:00 | 2025-09-04 18:50:00 | 48.3 | 24.7 | 155.6 |
| S2 | 11929 | 2025-02-28 14:20:00 | 2025-09-23 10:10:00 | 60.1 | 24 | 122.5 |
| S3 | 1118 | 2025-02-14 13:10:00 | 2025-06-25 08:10:00 | 0 | 335.7 | 551.8 |
| S4 | 12676 | 2025-03-01 07:10:00 | 2025-09-23 14:40:00 | 30.1 | 24.3 | 117.3 |
| S5 | 11814 | 2025-02-11 09:20:00 | 2025-09-22 20:00:00 | 19.1 | 28.3 | 115 |
<!-- END dataset -->

**Target.** The published column `target_mean_24h`. For row i it is the **mean soil moisture (% VWC) over rows i to i+143 of the published file, row i included**.
- Row i's own reading, which is also an input, is therefore 1 of the 144 averaged values.
- Because the file has gaps after cleaning, the 144-value window is counted in rows of the file, not in clock time. Row i+144 lies exactly 24 h after row i in 48.3 %, 60.1 %, 0 %, 30.1 % and 19.1 % of the rows of sectors 1 to 5 (table above).
- So the window often spans more than 24 h. We call it "the 144-row window target" and do not describe it as a 24-h forecast.

**Preprocessing.**
- The preprocessed files already contain the source authors' cleaning (resampling, interpolation, range clipping, spike and flat-line removal; Adamo et al., 2026, Sec. 4.2).
- We added no further cleaning and drop no rows.
- Missing input values stay missing: Extra Trees in scikit-learn 1.9 handles them natively.
- Agronomic classes (used only for stratification and for F1-macro and accuracy) map moisture onto the five classes Danger, Stress, Optimal, Excess and Saturation. They use each sector's soil thresholds PWP, MADP, FC and SP from Adamo et al. (2026), Table 2, with left-closed intervals.

**Figure 1** (`figures/fig4_dataset_soil_moisture.png`, the counterpart of the source paper's Fig. 4) shows the soil moisture of every retained row per sector. **Figure 2** (`figures/fig5_class_distribution.png`, counterpart of Fig. 5) shows the class shares of the target.

## 3 Methodology

### 3.1 Inputs

**F0: the 15 published input columns**, under the dataset's own names. All are known at row i, except the planned water volume:
- `soil_moisture`, `ec` and `ph` (sector probe, row i);
- `weather_temp`, `weather_humidity`, `weather_rain`, `weather_pressure`, `weather_wind_speed` and `weather_radiation` (reanalysis);
- `soil_temperature_0-7cm` and `soil_temperature_7-18cm` (reanalysis);
- `quarter` and `day_period` (calendar);
- `water_vol_past_4h`: litres applied over rows i−23 … i;
- `water_vol_to_24h`: litres **planned** over rows i … i+143, the same window as the target. This is the decision variable of the irrigation optimisation for which the dataset was built. It is not a past measurement.

**F1 = F0 plus 21 features from past values only.**
- They are computed on a regular 10-min grid built from the published rows. Grid bins with no published row are missing.
- Every feature of bin t uses bins ≤ t only. A unit test checks that changing future values leaves them unchanged (`tests/`).
- Notation:
  - m(t) = the moisture reading in bin t;
  - "last reading at t − h" = the most recent reading in [t − h − 2 h, t − h], carried forward at most 2 h;
  - 1 h = 6 bins.

| Feature | Definition |
|---|---|
| `sm_lag_1h`, `sm_lag_3h`, `sm_lag_6h`, `sm_lag_24h` | last reading at t − 1, 3, 6, 24 h |
| `sm_diff_1h`, `sm_diff_6h`, `sm_diff_24h` | m(t) − `sm_lag_{h}` |
| `sm_mean_6h` | mean of the readings in the 36 bins ending at t (at least 1 reading) |
| `sm_mean_24h`, `sm_min_24h`, `sm_max_24h` | mean, minimum and maximum of the readings in the 144 bins ending at t (at least 3 readings) |
| `sm_trend_6h` | (mean of bins t−17 … t − mean of bins t−35 … t−18) / 3, in % VWC per hour |
| `hours_since_irrigation` | hours since the last bin ≤ t with applied water > 0, capped at 240 h (240 if none) |
| `water_vol_past_24h` | litres applied in the 144 bins ending at t (irrigation minutes × 1.1 L/min, the flow rate of the published volumes) |
| `hour_sin`, `hour_cos` | sin and cos of 2π · (hour + minute/60) / 24 |
| `doy_sin`, `doy_cos` | sin and cos of 2π · day-of-year / 365.25 |
| `temp_mean_24h`, `radiation_mean_24h`, `rain_mean_24h` | mean over 144 bins of the weather series lagged by 1 h (at least 6 values), so that no hourly reanalysis value after t is used |

### 3.2 Model

- **Algorithm.** Extra Trees regressor (scikit-learn 1.9.1, `ExtraTreesRegressor`, `n_jobs = 1`, `random_state` = the run seed).
- **Target.** The level target: the model predicts the window mean directly.
- **Per sector.** One model per sector, trained only on that sector's rows.
- **Constraints.** No monotone constraint.
- **Search space** (Optuna):
  - `n_estimators` ∈ {100, 150, …, 500};
  - `max_depth` ∈ {3, …, 16};
  - `min_samples_leaf` ∈ {1, …, 50} (log scale);
  - `max_features` ∈ [0.3, 1.0].
  
  All other settings are scikit-learn defaults: squared-error criterion, no bootstrap.

**How the configuration was chosen.**
- ET-level-F1 was chosen from 66 screened configurations: 16 algorithms × {level, change} target × {F0, F1}, plus a hybrid. The screen used outer seed 42 and 10 inner trials, under the evaluation protocol of §3.4.
- The 5 best were then run with 30 trials and 5 seeds; ET-level-F1 ranked first (`reports/tables/phase4_final_rank.csv`).
- The choice was therefore made on the same data that the results below describe.

### 3.3 Tuning: nested cross-validation

- Inside each outer training fold, hyperparameters are tuned with Optuna's TPE sampler (seed = the outer seed): **30 trials**, minimising the mean MAE of a **3-fold inner grouped CV**. The inner CV uses the same 3-day blocks and stratification as the outer CV.
- The best setting is then refitted on the whole outer training fold and scored on the outer test fold.
- All 125 outer folds (5 sectors × 5 seeds × 5 folds) ran their 30 trials.
- The values chosen, as median [min, max] over the 25 outer folds of each sector:

<!-- BEGIN hyperparams -->
| sector | outer folds | trials per fold (min-max) | n_estimators | max_depth | min_samples_leaf | max_features |
|---|---|---|---|---|---|---|
| 1 | 25 | 30-30 | 300 [100, 500] | 14 [10, 16] | 2 [1, 13] | 0.86 [0.35, 1.00] |
| 2 | 25 | 30-30 | 300 [100, 500] | 12 [8, 16] | 1 [1, 4] | 0.92 [0.50, 1.00] |
| 3 | 25 | 30-30 | 200 [100, 400] | 12 [8, 16] | 1 [1, 3] | 0.96 [0.77, 1.00] |
| 4 | 25 | 30-30 | 250 [100, 500] | 14 [7, 16] | 2 [1, 4] | 0.79 [0.34, 0.99] |
| 5 | 25 | 30-30 | 250 [100, 500] | 13 [7, 16] | 1 [1, 8] | 0.82 [0.36, 0.96] |
<!-- END hyperparams -->

### 3.4 Evaluation protocol

This is the dataset's source-paper protocol (Adamo et al., 2026, Sec. 4.4.1).
- **Blocks.** Each sector's rows are split into consecutive 3-day blocks counted from its first timestamp.
- **Folds.** Blocks are assigned to 5 folds with `StratifiedGroupKFold(shuffle=True)`, stratified on the agronomic class of each row's target.
- **Seeds.** The assignment is repeated with 5 seeds (42–46).
- **Metrics**, per outer fold:
  - MAE, RMSE and R² of the moisture prediction;
  - F1-macro and accuracy after mapping prediction and target to the five agronomic classes. F1-macro averages over the classes present in the target or the prediction.
- **Aggregation.**
  - A seed's value is the mean of its 5 fold scores.
  - We report the mean ± standard deviation over the 5 seeds.
  - "Mean over sectors" is unweighted.
- **Reference.** Persistence (prediction = the reading at row i), evaluated on the same folds. It needs no training. It is shown only as a reference point and is not a claim about the model.

### 3.5 Figures and refits

**No refit.** The class shares (Fig. 2) and the predicted-vs-target plot (Fig. S3) use the recorded out-of-fold predictions.

**Fig. 3, sensitivity.** Refits of the seed-42 fold models with their recorded hyperparameters.
- Each row is scored by the model of the fold in which it is a test row.
- The refits reproduce the recorded predictions:

<!-- BEGIN identity -->
| Model | Fig. 6 refits: max \|refit − recorded prediction\| (% VWC), 25 fold models | Fig. 7 refits: max \|Σ SHAP + base − prediction\| (% VWC) |
|---|---|---|
| ET-level-F1 | 0.0e+00 | 8.5e-13 |
| reproduction | 0.0e+00 | 6.9e-05 |
<!-- END identity -->

(Only the ET-level-F1 row concerns this document. The other row is a second model, refitted for the supervisor's comparison.)

**Fig. 4, Fig. S1 and Fig. S2: one refit per sector on all rows**, with the recorded hyperparameters of seed 42, outer fold 0, chosen by position.
- Fig. 4 is the global SHAP importance; S1 is the SHAP summary; S2 is the impurity importance.
- SHAP values are path-dependent TreeSHAP on 500 random rows per sector (seed 42).
- The global importance is the unweighted mean over sectors of each sector's mean |SHAP|.

## 4 Results

### 4.1 Accuracy per sector

ET-level-F1 under the source-paper protocol. Each cell is the mean ± std over 5 seeds (`reports/tables/p9_et_l0.csv`):

<!-- BEGIN et_table -->
| Sector | F1-macro | Accuracy | MAE (% VWC) | R² | RMSE (% VWC) |
|---|---|---|---|---|---|
| 1 | 0.959 ± 0.005 | 0.962 ± 0.004 | 0.800 ± 0.103 | 0.979 ± 0.003 | 1.848 ± 0.156 |
| 2 | 0.892 ± 0.014 | 0.953 ± 0.004 | 0.515 ± 0.011 | 0.984 ± 0.001 | 1.316 ± 0.031 |
| 3 | 0.725 ± 0.020 | 0.830 ± 0.020 | 2.764 ± 0.165 | 0.867 ± 0.020 | 3.480 ± 0.196 |
| 4 | 0.816 ± 0.005 | 0.905 ± 0.005 | 1.318 ± 0.068 | 0.946 ± 0.004 | 2.272 ± 0.046 |
| 5 | 0.974 ± 0.005 | 0.972 ± 0.004 | 1.369 ± 0.165 | 0.984 ± 0.007 | 2.405 ± 0.253 |
| mean (unweighted over sectors) | 0.873 ± 0.005 | 0.924 ± 0.005 | 1.353 ± 0.082 | 0.952 ± 0.006 | 2.264 ± 0.106 |
<!-- END et_table -->

Range over the 5 seeds (lowest to highest seed-level value):

<!-- BEGIN et_range -->
| Sector | MAE (% VWC) | R² |
|---|---|---|
| 1 | 0.717 to 0.979 | 0.974 to 0.982 |
| 2 | 0.503 to 0.532 | 0.983 to 0.985 |
| 3 | 2.470 to 2.868 | 0.854 to 0.903 |
| 4 | 1.250 to 1.414 | 0.942 to 0.951 |
| 5 | 1.172 to 1.573 | 0.975 to 0.992 |
| mean (unweighted over sectors) | 1.226 to 1.424 | 0.948 to 0.961 |
<!-- END et_range -->

Reference, persistence on the same folds (prediction = the reading at row i, no training):

<!-- BEGIN persistence -->
| Sector | MAE (% VWC) | R² |
|---|---|---|
| 1 | 3.307 ± 0.000 | 0.817 ± 0.001 |
| 2 | 1.953 ± 0.001 | 0.896 ± 0.001 |
| 3 | 13.250 ± 0.078 | -1.704 ± 0.095 |
| 4 | 3.198 ± 0.008 | 0.750 ± 0.005 |
| 5 | 4.074 ± 0.001 | 0.933 ± 0.001 |
| mean (unweighted over sectors) | 5.156 ± 0.015 | 0.338 ± 0.020 |
<!-- END persistence -->

**Figures.**
- **Figure S4** (`figures/figS4_et_metrics_per_sector.png`) shows the five metrics per sector with their seed spread.
- **Figure S3** (`figures/figS3_et_pred_vs_target.png`) plots the out-of-fold predictions of seed 42 against the target.

### 4.2 Class distribution (Figure 2)

Class shares in %: the target over all rows, and ET-level-F1's out-of-fold predictions pooled over 5 seeds (`reports/tables/p9_class_shares.csv`):

<!-- BEGIN class_shares_et -->
| Sector | Series | Danger | Stress | Optimal | Excess | Saturation |
|---|---|---|---|---|---|---|
| 1 | target | 19.5 | 44.7 | 35.8 | 0.0 | 0.0 |
| 1 | ET-level-F1 (out-of-fold) | 20.8 | 41.5 | 37.7 | 0.0 | 0.0 |
| 2 | target | 60.5 | 14.2 | 25.4 | 0.0 | 0.0 |
| 2 | ET-level-F1 (out-of-fold) | 61.4 | 12.1 | 26.4 | 0.0 | 0.0 |
| 3 | target | 0.0 | 0.7 | 55.7 | 23.3 | 20.2 |
| 3 | ET-level-F1 (out-of-fold) | 0.0 | 0.0 | 60.0 | 28.1 | 11.9 |
| 4 | target | 0.0 | 58.1 | 35.9 | 5.8 | 0.1 |
| 4 | ET-level-F1 (out-of-fold) | 0.0 | 56.7 | 38.6 | 4.6 | 0.0 |
| 5 | target | 24.4 | 43.0 | 32.6 | 0.0 | 0.0 |
| 5 | ET-level-F1 (out-of-fold) | 23.2 | 44.0 | 32.8 | 0.0 | 0.0 |
<!-- END class_shares_et -->

- **Sectors 1, 2, 4 and 5.** The out-of-fold predictions reproduce the target's class mix within 3.2 percentage points in every class. The largest gap is S1 Stress: 41.5 % predicted vs 44.7 % in the target.
- **Sector 3.** The extreme class is under-predicted and the middle classes are over-predicted:
  - Saturation: 11.9 % predicted vs 20.2 %;
  - Excess: 28.1 % vs 23.3 %;
  - Optimal: 60.0 % vs 55.7 %.

### 4.3 Sensitivity to added irrigation (Figure 3)

For each row we computed Δ_VWC = f(x, w + Δw) − f(x, w), with Δw = +10, +30, +60, +120 and +180 min of irrigation at 1.1 L/min (+11 to +198 L). The table gives the median [quartiles] in % VWC and the share of rows where the predicted gain is negative (`reports/tables/p9_sensitivity_boxstats.csv`):

<!-- BEGIN sensitivity_et -->
| Sector | Model | +10 min | +30 min | +60 min | +120 min | +180 min |
|---|---|---|---|---|---|---|
| 1 | ET-level-F1 | +0.434 [+0.014, +0.638]; < 0: 13.8 % | +0.917 [+0.035, +1.451]; < 0: 16.1 % | +1.888 [+0.064, +2.574]; < 0: 16.1 % | +2.914 [+0.100, +4.041]; < 0: 16.1 % | +3.679 [+0.113, +4.730]; < 0: 17.3 % |
| 2 | ET-level-F1 | +0.198 [+0.032, +0.246]; < 0: 13.4 % | +0.610 [+0.093, +0.860]; < 0: 16.1 % | +1.074 [+0.162, +1.500]; < 0: 18.1 % | +1.382 [+0.233, +2.052]; < 0: 19.5 % | +1.483 [+0.226, +2.212]; < 0: 21.3 % |
| 3 | ET-level-F1 | -0.008 [-0.191, +0.149]; < 0: 53.8 % | -0.001 [-0.434, +0.591]; < 0: 50.6 % | +0.005 [-0.897, +0.970]; < 0: 47.7 % | +0.054 [-1.172, +1.070]; < 0: 42.5 % | +0.190 [-0.670, +1.122]; < 0: 38.2 % |
| 4 | ET-level-F1 | +0.000 [-0.018, +0.168]; < 0: 45.0 % | -0.003 [-0.086, +0.301]; < 0: 51.8 % | -0.012 [-0.213, +0.561]; < 0: 53.6 % | +0.001 [-0.179, +0.901]; < 0: 49.1 % | +0.029 [-0.129, +1.159]; < 0: 42.4 % |
| 5 | ET-level-F1 | +0.220 [+0.011, +0.902]; < 0: 18.9 % | +0.654 [+0.012, +1.374]; < 0: 22.2 % | +0.955 [+0.000, +1.983]; < 0: 24.5 % | +1.002 [-0.030, +2.113]; < 0: 26.9 % | +1.006 [-0.035, +2.122]; < 0: 27.0 % |
<!-- END sensitivity_et -->

- **Sectors 1, 2 and 5.** The median predicted gain rises with the added water. From +10 to +180 min it goes from +0.434 to +3.679 % VWC in S1, from +0.198 to +1.483 in S2, and from +0.220 to +1.006 in S5. The rise flattens beyond +60 min in S2 and S5.
- **Sectors 3 and 4.** The median gain stays close to zero (S3 −0.008 to +0.190; S4 0.000 to +0.029).
- **Negative gains.** The model has no monotone constraint, so for some rows more water lowers the prediction:
  - 13.4–27.0 % of rows in S1, S2 and S5;
  - 38.2–53.8 % in S3 and 42.4–53.6 % in S4.
- **Consequence.** As fitted, the model's water response is not physically consistent in S3 and S4. It should not be used to choose irrigation volumes there without a monotone constraint or a separate response model (§6).

### 4.4 Feature importance (Figure 4, Figures S1 and S2)

The ten features with the largest global mean |SHAP| (`reports/tables/p9_shap_global.csv`):

<!-- BEGIN shap_et -->
| Rank | feature | mean \|SHAP\| (% VWC) |
|---|---|---|
| 1 | doy_sin | 2.121 |
| 2 | quarter | 1.863 |
| 3 | sm_max_24h | 1.838 |
| 4 | sm_mean_6h | 1.274 |
| 5 | sm_mean_24h | 1.249 |
| 6 | doy_cos | 1.133 |
| 7 | soil_moisture | 0.851 |
| 8 | water_vol_to_24h | 0.673 |
| 9 | sm_lag_1h | 0.655 |
| 10 | hours_since_irrigation | 0.516 |
<!-- END shap_et -->

- **Global ranking.** Two groups of features dominate:
  - **calendar position**: doy_sin, quarter, doy_cos;
  - **recent moisture history**: sm_max_24h, sm_mean_6h, sm_mean_24h.
  
  Then come the current reading (soil_moisture, 0.851) and the planned water volume (water_vol_to_24h, 0.673).
- **Per sector, the top feature** (`reports/tables/p9_shap_by_sector.csv`):
  - S1 doy_sin (2.52);
  - S2 quarter (4.69);
  - S3 doy_cos (3.94);
  - S4 sm_max_24h (2.17);
  - S5 sm_max_24h (4.20).
- **Water.** The planned water volume matters most in S3: mean \|SHAP\| 1.668, against 0.242 to 0.613 in the other sectors.
- **Impurity importance** (Fig. S2) puts the same features first: sm_max_24h, doy_sin, quarter, sm_mean_6h and sm_mean_24h have the largest mean over sectors (`reports/tables/p9_et_mdi.csv`).
- **Unused inputs.** Several inputs get almost no weight. Seven have a mean |SHAP| below 0.01 % VWC: weather_rain, sm_diff_1h, sm_diff_6h, weather_radiation, sm_trend_6h, weather_humidity and hour_sin (Fig. 4).

## 5 Discussion

**Accuracy differs most where the data is thinnest.**
- Sectors 1, 2, 4 and 5 each have 9,531 to 12,676 rows. Their MAE is 0.515 to 1.369 % VWC, with R² of 0.946 or more.
- Sector 3 has 1,118 rows, and its 144-row window spans a median of 335.7 h. Its MAE is the highest (2.764 % VWC) and its R² the lowest (0.867).
- F1-macro is clearly below accuracy in S2, S3 and S4 (for example S4: 0.816 vs 0.905). Rare classes are predicted less well than the frequent ones, which dominate accuracy.

**What the model relies on.**
- Calendar position and the last 6 to 24 h of moisture explain most of the predictions (Fig. 4, Fig. S1).
- This fits a target that averages 144 rows ahead: the season and the recent level fix most of the window mean.
- It also means the model largely locates each row within the season. Under a CV that leaves neighbouring 3-day blocks in training (§6, limitation 3), that is easier than forecasting an unseen period. So the reported accuracy should be read as interpolation within one season.

**Where the errors are.** Fig. S3 shows the largest errors in a few runs of consecutive rows.
- In sectors 1, 2 and 5 the predictions stay near the current moisture level (about 40–48 % VWC) while the target is far lower.
- These rows lie just before a gap in the file or the end of the irrigation season: S1 in mid-April and on 13 July, S2 on 26–29 June, S5 on 1–2 September (out-of-fold predictions, seed 42).
- Their 144-row window jumps across the gap into a much drier period. The inputs at row i carry little sign of that drop.

**The water response.**
- The planned water volume ranks eighth globally, so the model does use the irrigation plan. But its response is not monotone.
- In sectors 3 and 4 the median predicted gain from extra water is close to zero, and about half of the rows show a negative gain (Fig. 3).
- So, as fitted, the model describes the moisture that accompanied a given plan in the historical data. That is not the causal effect of changing the plan. Historically, irrigation was triggered by falling moisture, which confounds the two.

## 6 Limitations

1. **The planned water volume is an input.** `water_vol_to_24h` is the irrigation volume planned over the same rows as the target.
   - The model is conditional on that plan. It predicts what the window mean will be *given* the water that will be applied; it does not forecast moisture without a plan.
   - Historically, the plan was produced by a controller that reacted to falling moisture. The learned effect of water is therefore confounded with the conditions that triggered irrigation.
   - The model has no monotone constraint. Fig. 3 shows where more water lowers the prediction.
2. **CV estimates only; no held-out test.** All numbers are cross-validation estimates on the same rows on which the configuration was selected (§3.2). No independent test period was set aside for this target.
3. **Adjacent CV blocks share information.**
   - Each target averages the next 144 rows. The rows near the end of a 3-day block therefore have target windows that reach into the next block, and that block is often in a training fold.
   - Training and test rows can thus share target readings, so **the reported accuracy is optimistic, by an amount not measured here**. The persistence reference is evaluated the same way but needs no training, so it does not benefit.
   - A purged evaluation that removes such overlaps is planned but has not been completed.
4. **The target is a row-window mean, not a fixed-horizon forecast.** In sector 3 the window spans a median of 335.7 h. Results should not be read as next-day forecasts. On a fixed 24-h clock-time target with a chronological split (not reported here), our models did not outperform persistence.
5. **One site and one season, with reanalysis weather.** Nothing is shown about other farms, other years, or open-field conditions in Egypt.

## 7 Conclusion

**What was done.** We documented a per-sector Extra Trees model (ET-level-F1) for the 144-row moving-window soil-moisture target of a public five-sector irrigation dataset. It uses the 15 published inputs plus 21 past-data features. It was tuned by nested cross-validation and evaluated with the source paper's grouped 3-day-block CV over 5 seeds.

**Results.**
- Mean MAE: 1.353 ± 0.082 % VWC, unweighted over sectors.
- Mean R²: 0.952 ± 0.006.
- Per-sector MAE: 0.515 to 2.764 % VWC.

**What these numbers are.** They are optimistic cross-validation estimates, not test results, because neighbouring blocks share target readings. The model's response to planned water is not monotone in two of the five sectors.

**Next steps.**
1. A purged evaluation that removes the shared readings.
2. A monotone constraint on the water input.
3. A chronological test on new data, such as the AquaGuard field nodes.

## References

1. Adamo, T., Colizzi, L., Dimauro, G., Guerriero, E., Lomonte, N. (2026). Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions. *Smart Agricultural Technology* 15, 102558. https://doi.org/10.1016/j.atech.2026.102558
2. Adamo, Tommaso; Colizzi, Lucio; Dimauro, Giovanni; Guerriero, Emanuela; Lomonte, Nunzia (2026), "Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation", Mendeley Data, V2, doi: 10.17632/c837v6p8ph.2. Licence CC BY 4.0.
3. Open-Meteo Historical Weather API (CC BY 4.0), based on ERA5 reanalysis, ECMWF / Copernicus Climate Change Service.
4. Geurts, P., Ernst, D., Wehenkel, L. (2006). Extremely randomized trees. *Machine Learning* 63, 3–42.
5. Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research* 12, 2825–2830.
6. Akiba, T., Sano, S., Yanase, T., Ohta, T., Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proc. 25th ACM SIGKDD*, 2623–2631.
7. Lundberg, S. M. et al. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence* 2, 56–67.

**Changes to the dataset (CC BY 4.0).** The published preprocessed files were used unchanged. The 21 F1 features are derived from them and stored separately. No original file was modified.

## Figures

All figures are in `reports/paper/figures/` as PNG (300 dpi) and PDF. The map to the source paper's figures is in `reports/paper/FIGURE_MAP.md`.

| No. | File | Content |
|---|---|---|
| 1 | `fig4_dataset_soil_moisture` | Soil moisture of the retained rows per sector (data, no model) |
| 2 | `fig5_class_distribution` | Class shares: target and out-of-fold predictions |
| 3 | `fig6_sensitivity` | Predicted moisture gain for +10 … +180 min of irrigation (refit, labelled) |
| 4 | `fig7_shap_global` | Global mean \|SHAP\| per feature (refit, labelled) |
| S1 | `figS1_et_shap_summary` | SHAP summary per sector (refit, labelled) |
| S2 | `figS2_et_feature_importance` | Impurity (MDI) importance per sector (refit, labelled) |
| S3 | `figS3_et_pred_vs_target` | Out-of-fold prediction vs target, seed 42 |
| S4 | `figS4_et_metrics_per_sector` | Five metrics per sector, mean ± std over 5 seeds |
