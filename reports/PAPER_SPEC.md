# PAPER_SPEC — Adamo et al. (2026), what the paper says about the prediction model

Source: T. Adamo, L. Colizzi, G. Dimauro, E. Guerriero, N. Lomonte, *Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions*, Smart Agricultural Technology 15 (2026) 102558 (file `p2irre.pdf`, 17 pages). Page numbers below are the journal page numbers printed at the bottom of each page (1–17).

Conventions in this file:
- A number taken from the paper is quoted with its page and table/figure.
- **"not stated in the paper"** means the paper does not give it. Where the dataset's own documentation or code (`Soil Moisture, … Dat/README.md`, `DATA_DICTIONARY.md`, `03_code/`) fills the gap, this is said explicitly and labelled *dataset docs* or *authors' code*. These are not the paper.
- No number here is estimated. Values that can only be read off a chart are not given; only their ranking or qualitative pattern is reported.

---

## 1. Role of the ML model in the paper (confirmed from the text)

- Each sector *s* has a regression model *f_s* that approximates the soil-moisture response *y_s* to a candidate water allocation *w_s*, given the observed state **x**\*_s (p. 4, "Notation for machine learning model"; p. 5, Eq. 7: *y_s = f_s(**x**\*_s, w_s)*).
- The trained *f_s* is embedded in a MILP as linear and binary constraints (p. 6, Sec. 3.1; Appendix A, Eqs. A.1–A.6, p. 16). Embedding was done with `gurobi-machinelearning` 1.5.5 (p. 11, Sec. 5.1; p. 12, Sec. 5.2).
- **Is the choice of model limited to MILP-embeddable models? Yes, confirmed.**
  - p. 6: "The literature on EDML provides MILP embedding formulations for several classes of regression models, including linear regressors, decision trees, random forests, gradient boosting regressors, and neural networks."
  - p. 10, Sec. 4.4.1: "Model selection was strictly constrained by compatibility with the MILP embedding techniques for tree-based ensembles established in the literature [32–34]."
  - p. 8, Sec. 4.3: "training *f_s* as a regressor rather than a classifier is a structural requirement of the EDML paradigm".
  - Only tree-based models were benchmarked (DT, RF, GB, XGBoost; p. 10).
  - So the paper restricted itself to tree models even though it says linear models and neural networks can also be embedded (p. 6).

## 2. The prediction task

| Item | What the paper says | Source |
|---|---|---|
| Target | **Mean Trend Target** ȳ_{t→t+T̄}: "the rolling average of the VWC over the upcoming irrigation period [t, t+T̄]" | p. 8, Sec. 4.3.2 |
| Target unit | % VWC (volumetric water content as the probe's relative 0–100 output). Fig. 4's y-axis reads "Soil moisture (% VWC)" | p. 9, Fig. 4; p. 7 |
| Irrigation period T̄ (target window) | 24 h. In the training data "the supply window and the irrigation period therefore coincide (T = T̄ = 24 h)" | p. 7; p. 11 Sec. 5 (T̄ = 24 h) |
| Time step | 10 min ("resampled into regular 10 min intervals using mean aggregation") | p. 8, Sec. 4.2 |
| Horizon / output | One scalar per sample: the mean over the next 24 h. Not a multi-step forecast | p. 4–5 ("a single scalar value *y_s*"); p. 8 |
| Per-sector or global | **One model per sector** (Table 3; p. 9–10: "justifies the per-sector training approach") | p. 9–10, p. 11 Table 3 |
| How a sample is built | **Not stated in the paper** in so many words. The pipeline description (10-min resampling, rolling forward target, past-4 h water window) implies one sample per 10-min timestamp. It is not one sample per irrigation event. Sec. 5.1 draws "50 historical data points" per sector from "the existing preprocessed datasets" | p. 8–9; p. 11 |
| Decidable input *w_s* | `water_vol_to_T̄`: "the total water volume delivered to sector *s* over the irrigation period T̄, obtained by aggregating the individual irrigation events (liters_total) recorded during the training campaign". At inference, the optimiser sets it to the planned allocation | p. 8, Sec. 4.3.2 |
| Water conversion | `liters_total = irrigation_duration × q_s` (Eq. 14), q_s = 0.4 L/min for Sector 5 and 1.1 L/min for Sectors 1–4 | p. 8, Eq. 14 |

### 2.1 Inputs

The paper never lists the features in one table. The complete list below comes from the 15 bars of the global SHAP plot (Fig. 7, p. 12), cross-checked against the text.

| # | Feature (name in Fig. 7) | Description in the paper | Source |
|---|---|---|---|
| 1 | `soil_moisture` | VWC reading x\*_{s,SM} (the current state) | p. 4, p. 7 |
| 2 | `ec` | Soil electrical conductivity (sector probe) | p. 7 |
| 3 | `ph` | Soil pH (sector probe) | p. 7 |
| 4 | `weather_temp` | Ambient temperature (ERA5) | p. 7 |
| 5 | `weather_humidity` | Relative humidity (ERA5) | p. 7 |
| 6 | `weather_rain` | Precipitation (ERA5) | p. 7 |
| 7 | `weather_pressure` | Atmospheric pressure (ERA5) | p. 7 |
| 8 | `weather_wind_speed` | Wind speed (ERA5) | p. 7 |
| 9 | `weather_radiation` | Solar radiation (ERA5) | p. 7 |
| 10 | `soil_temperature_0-7cm` | Soil temperature 0–7 cm (ERA5) | p. 7 |
| 11 | `soil_temperature_7-18cm` | Soil temperature 7–18 cm (ERA5) | p. 7 |
| 12 | `quarter` | "macro-seasonal quarters" | p. 8 |
| 13 | `day_period` | "discretized diurnal phase (Morning, Afternoon, Evening, Night)" | p. 8 |
| 14 | `water_vol_past_4h` | Water delivered over [t − ΔT, t], ΔT = 4 h | p. 8–9 |
| 15 | `water_vol_to_24h` | Decidable variable *w_s*: water delivered over [t, t + T̄] | p. 8 |

- "all other redundant irrigation logs were removed" (p. 9), so `liters_total` and `irrigation_duration_minutes` are **not** inputs.
- Calendar fields `month`, `day` and `hour` appear in the published dataset but not in Fig. 7. We take them as not used (ASSUMPTIONS.md A-02).

## 3. Algorithm and hyperparameters

| Item | Paper | Source |
|---|---|---|
| Candidates | Decision Tree, Random Forest, Gradient Boosting (`scikit-learn`), XGBoost (`xgboost`) | p. 10, Sec. 4.4.1 |
| Selected | **XGBoost in all five sectors** | p. 11, Table 3 |
| Selection criterion | "the candidate regressor maximizing the R² score during the 3-day Group-CV was retained" | p. 10 |
| Constraint | XGBoost trained with a **monotonic constraint** on `water_vol_to_T̄` (more water never lowers predicted moisture) | p. 10 |
| Hyperparameters (n_estimators, max_depth, learning_rate, subsample, …) | **not stated in the paper** | — |
| Hyperparameter tuning procedure | **not stated in the paper** | — |
| Random seed | **not stated in the paper** | — |
| Software versions for ML | **not stated in the paper** (only Gurobi 12.0.3 and gurobi-machinelearning 1.5.5 for the MILP, p. 12) | — |
| Stated reasons for the choice | (i) compatibility with MILP embedding of tree ensembles (p. 10); (ii) highest R² in 3-day Group-CV (p. 10); (iii) monotonicity for physical consistency of the mapping used by the optimiser (p. 10) | p. 10 |

## 4. Preprocessing and filtering (p. 8, Sec. 4.2)

1. Resample raw series to a regular 10-min grid by mean aggregation.
2. Convert valve ON/OFF logs to litres: `liters_total = irrigation_duration × q_s` (Eq. 14).
3. Calendar features: quarter and a four-level day period.
4. Missing data:
   - ERA5 weather: complete, nothing needed.
   - Actuator gaps (≈ 10 %): "listwise deletion".
   - Soil-sensor sparsity (60–70 %): caused by the dead-band transmission policy, so these gaps were "reconstructed using linear interpolation". **No interpolation limit is stated in the paper.** (The authors' code `03_code/config.py` uses `INTERPOLATION_LIMIT = 2` steps.)
5. **Boundary clipping:** readings outside 0 %–115 % discarded; 100 %–115 % capped at 100 %.
6. **Spike removal:** rolling median filter (window = 9); points deviating more than 15.0 from the local median removed.
7. **Flatline truncation:** rolling standard deviation (window = 12); trailing segments with σ ≈ 0 removed.
8. Fig. 4 (p. 9) shows the effect per sector (retained vs discarded samples).

Not stated in the paper: whether pH/EC error codes were filtered; the minimum coverage needed for a 24-h mean window; whether windows are counted in rows or in clock time; whether the 24-h window includes time *t*.

Sensing context (p. 7):
- Dead-band logging: a value is transmitted every 10 min only if it deviates more than 3 % from the last logged value.
- Actuators report ON/OFF at 1-min intervals.
- A fertigation module samples sensors every 15 min and decides fertigation doses autonomously.
- The baseline irrigation was hysteresis control with the Table 1 ranges.
- Water was available continuously, so T = T̄ = 24 h.

## 5. Train / validation / test protocol (p. 10, Sec. 4.4.1)

| Item | Paper | Source |
|---|---|---|
| Strategies tried | (a) Time-Series CV with F ∈ {1, 3, 5} folds. Rejected because it was "highly unstable" under class imbalance: minority classes were missing from some chronological splits. (b) **Stratified Group CV** with non-overlapping temporal blocks | p. 10 |
| Block size | 3 days. Block sizes {2, 3, 5, 7, 10, 15} days were compared and 3 days "maximiz[ed] the Macro-averaged F1-Score" | p. 10 |
| Number of folds | **not stated in the paper** | — |
| Stratification label | "a representative distribution of agronomic classes across folds". The exact label (5 classes of the target?) is **not stated in the paper** | p. 10 |
| Shuffling / seed of block assignment | **not stated in the paper** | — |
| Separate hold-out test set for *f_s* | **not stated in the paper**. Table 3 metrics are labelled "based on 3-day Stratified Group CV". Sec. 4.4.2 mentions injecting values "into the test set" without defining it | p. 11 Table 3; p. 10 |
| Dates / sizes of folds | **not stated in the paper** | — |
| Aggregation of CV metrics (mean over folds vs pooled out-of-fold) | **not stated in the paper** | — |
| Classification metrics | Continuous predictions mapped to the agronomic classes of Sec. 2 / Table 2 (p. 8). Whether this uses the 5 macro classes or the 15 subclasses (m = 3) is **not stated** for Table 3 | p. 8 |

**This protocol is not chronological.** Random assignment of 3-day blocks to folds lets the model train on days after the test days. Because the target is a 24-h forward mean, a training row near a block edge overlaps in time with the target window of a test row in the next block. CLAUDE.md therefore requires Phase 1 to run both the paper's protocol and our chronological split.

## 6. Reported results

### 6.1 Prediction-level results (the model we must beat)

All five rows are from **Table 3, p. 11** ("Best performing tree-based models for the Mean Trend Target ȳ based on 3-day Stratified Group CV").

| Metric | Value | Scope | Source |
|---|---|---|---|
| Best model | XGBoost | Sector 1 | Table 3, p. 11 |
| F1-Macro | 0.97 | Sector 1 | Table 3, p. 11 |
| Accuracy | 0.95 | Sector 1 | Table 3, p. 11 |
| MAE | 1.71 | Sector 1 | Table 3, p. 11 |
| R² | 0.89 | Sector 1 | Table 3, p. 11 |
| F1-Macro | 0.97 | Sector 2 | Table 3, p. 11 |
| Accuracy | 0.96 | Sector 2 | Table 3, p. 11 |
| MAE | 0.60 | Sector 2 | Table 3, p. 11 |
| R² | 0.99 | Sector 2 | Table 3, p. 11 |
| F1-Macro | 0.66 | Sector 3 | Table 3, p. 11; also text p. 10 |
| Accuracy | 0.76 | Sector 3 | Table 3, p. 11 |
| MAE | 3.69 | Sector 3 | Table 3, p. 11; also text p. 10 |
| R² | 0.65 | Sector 3 | Table 3, p. 11; also text p. 10 |
| F1-Macro | 0.92 | Sector 4 | Table 3, p. 11 |
| Accuracy | 0.87 | Sector 4 | Table 3, p. 11 |
| MAE | 2.07 | Sector 4 | Table 3, p. 11 |
| R² | 0.92 | Sector 4 | Table 3, p. 11 |
| F1-Macro | 0.98 | Sector 5 | Table 3, p. 11 |
| Accuracy | 0.95 | Sector 5 | Table 3, p. 11 |
| MAE | 2.08 | Sector 5 | Table 3, p. 11 |
| R² | 0.98 | Sector 5 | Table 3, p. 11 |
| R² range | 0.8–0.99 | "mineral soil sectors" (1, 2, 4, 5) | text p. 10 |

- Unit of MAE: **not stated in the paper**. It is presumably % VWC, the unit of the target.
- RMSE: **not reported**.
- Overall (pooled) metrics: **not reported**.
- Per-fold spread (std): **not reported**.
- Results of the other candidates (DT, RF, GB): **not reported**.

Qualitative prediction-level results:
- **Fig. 6 (p. 11), sensitivity.** Δ_VWC = y_s(w_s + Δw_s) − y_s(w_s) for irrigation pulses of 10–180 min. Text (p. 11): increasing w_s "monotonically increased the predicted moisture gain" in mineral sectors; Sector 4 shows "high sensitivity (Δ_VWC ≈ +10 %)"; Sectors 1, 2 and 5 show a damped response; Sector 3 shows "extreme prediction variance".
- **Fig. 7 (p. 12), global SHAP.** Ranking by mean |SHAP|: ec > soil_temperature_7-18cm > soil_moisture > water_vol_to_24h > quarter > weather_temp > weather_pressure > ph > weather_wind_speed > water_vol_past_4h > weather_humidity > soil_temperature_0-7cm > weather_radiation > weather_rain > day_period. The paper gives no numeric values; the bars are not read off here.
- **Sec. 4.3.3, correlation (p. 10).** EC is "an exceptionally strong positive predictor (surpassing 0.8 in several sectors)" for mineral soils (Pearson). `water_vol_to_T̄` shows "a significant positive correlation" with the target in mineral sectors (no value given).
- **Fig. 5 (p. 10), class distribution of the target ("in the training data").** Text values: S1 Stress 54.8 %, Optimal 26.5 %; S2 Danger 56.1 %; S3 Optimal 34.0 %, Saturation 32.2 %, Excess 16.8 %, Stress 16.8 %; S4 Stress 49.6 %, Optimal 40.5 %; S5 Optimal 38.6 %, Stress 36.8 %, Danger 24.0 % (pp. 9–10).

### 6.2 Decision-level results (MILP and baselines; not the target of this project)

Setup:
- T = 90 min, T̄ = 24 h (p. 11, Sec. 5).
- 50 test scenarios. For each sector, 50 historical points were drawn by stratified sampling, one per class, from daytime hours 06:00–18:00, then randomly permuted and combined into system-wide cases (p. 11).
- Outcomes were evaluated by querying the same f_s (p. 11).

| Metric | Value | Scope | Source |
|---|---|---|---|
| Sector-instances in Optimal, EDML | 186 / 250 (74.4 %) | all sectors | p. 12, Fig. 8; Abstract |
| Optimal, Predictive Threshold | 161 / 250 | all | p. 12, Fig. 8 |
| Optimal, Fixed-Interval | 155 / 250 | all | p. 12, Fig. 8 |
| Optimal, Hysteresis | 154 / 250 | all | p. 12, Fig. 8 |
| Optimal, Original (historical) | 153 / 250 | all | Fig. 8, p. 13 |
| Danger / Stress / Excess, Original | 24 / 37 / 29 (Saturation label 7) | all | Fig. 8, p. 13 |
| Danger / Stress / Excess, Fixed-Interval | 14 / 49 / 27 | all | Fig. 8, p. 13 |
| Danger / Stress / Excess, Hysteresis | 14 / 64 / 13 | all | Fig. 8, p. 13; text p. 12 |
| Danger / Stress / Excess, Predictive Threshold | 14 / 57 / 13 | all | Fig. 8, p. 13 |
| Danger / Stress / Excess / Saturation, EDML | 6 / 43 / 10 / 5 | all | Fig. 8, p. 13; text p. 12–13 |
| EDML Optimal-Med share | 102 of 186 | all | p. 13, Sec. 6.1.1 |
| Fixed-Interval in Optimal-High | 21 | all | p. 13 |
| Predictive Threshold in Optimal-Low | 80 | all | p. 13 |
| Hysteresis in Stress-Low / Stress-High | 22 / 37 | all | p. 13 |
| Excess-High, Original / Fixed-Interval | 12 / 3 | all | p. 13 |
| EDML Excess in Excess-Low | 6 of 10 | all | p. 13 |
| EDML Danger in Danger-Med | 3 of 6 | all | p. 13 |
| Total water, Fixed-Interval | 21,600 L | all, 50 cases | p. 13–14, Fig. 10 |
| Total water, Hysteresis | 7,389 L | all | p. 14, Fig. 10 |
| Total water, Predictive Threshold | 9,072 L | all | p. 13, Fig. 10 |
| Total water, EDML | 4,514 L | all | p. 13, Fig. 10 |
| Water saving vs Fixed / Predictive / Hysteresis | 79.1 % / 50.2 % / 38.9 % | all | Abstract; p. 13–14; p. 15 |
| Fixed-Interval per sector | 4,950 L (S1–S4), 1,800 L (S5) | sector | p. 14, Fig. 11 |
| EDML per sector | w1 = 1,437.7 L, w2 = 2,357.9 L, w3 = 231.0 L, w4 = 342.1 L, w5 = 151.2 L | sector | p. 14–15, Fig. 11 |
| Predictive Threshold / Hysteresis, Sector 1 | 2,475.0 L / 2,178.0 L | Sector 1 | p. 14 |
| Predictive Threshold / Hysteresis, Sector 3 | 1,287.0 L / 1,287.0 L | Sector 3 | p. 15 |
| Solver runtime | < 0.3 s up to N = 50 sectors | scalability | Abstract; p. 15 |
| Optimisation success rate | 100 % | all sizes and core counts | p. 15 |
| Scalability setup | N = 5…50 (step 5); 1, 2, 4, 8 cores; 600 s limit; Apple M3, 16 GB, Gurobi 12.0.3 | — | p. 12 |

Notes:
- Fig. 8's Saturation counts for the four active strategies are not printed as labels. The text gives EDML = 5 (p. 12).
- Fig. 11's EDML Sector 1 label is hard to read at our rendering. We quote the text value (p. 14).

## 7. Inventory of figures and tables

| Item | Page | What it shows | Axes | About the prediction model? |
|---|---|---|---|---|
| Fig. 1 | 4 | Schematic of the five soil-moisture states and thresholds PWP/MADP/FC/SP | none (illustration) | No (defines classes used by metrics) |
| Fig. 2 | 5 | Operational structure of an irrigation period (supply window T, period T̄, reservoir, scheduling) | none (diagram) | No |
| Fig. 3 | 7 | Photos of the greenhouse sectors | — | No |
| Fig. 4 | 9 | Per-sector soil-moisture series: retained vs discarded by cleaning | x: date 2025-03…2025-09; y: soil moisture (% VWC), 0–100 | Data / preprocessing (input to the model) |
| Fig. 5 | 10 | Pie charts: agronomic-class distribution of the Mean Trend Target per sector | — (pie) | Yes: target distribution |
| Fig. 6 | 11 | Box plots: predicted Δ_VWC for +10/+30/+60/+120/+180 min scenarios per sector | x: irrigation scenario; y: predicted VWC gain (%) | **Yes** (sensitivity of f_s) |
| Fig. 7 | 12 | Global SHAP mean \|SHAP\| per feature, aggregated over sectors | x: mean \|SHAP value\|; y: feature | **Yes** (interpretability of f_s) |
| Fig. 8 | 13 | Stacked bars: class counts of predicted outcomes, 5 strategies, 250 sector-samples | x: strategy; y: count | No (decision) |
| Fig. 9 | 14 | Subclass (Low/Med/High) breakdown per class and strategy | x: strategy; y: count | No (decision) |
| Fig. 10 | 14 | Total water per strategy | x: strategy; y: litres (L) | No (decision) |
| Fig. 11 | 15 | Water per sector per strategy | x: sector; y: total litres (L) | No (decision) |
| Table 1 | 7 | Baseline hysteresis targets per sector (S1&2 40–60 %, S3 60–80 %, S4 80–90 %, S5 70–90 %) and soil types | — | No (data context) |
| Table 2 | 8 | Thresholds K_s: PWP/MADP/FC/SP per soil type | — | Used to compute F1/Accuracy |
| Table 3 | 11 | Best model per sector: F1-Macro, Accuracy, MAE, R² (3-day Stratified Group CV) | — | **Yes: the numbers to reproduce** |
| Appendix A | 16 | MILP embedding of a gradient-boosting regressor (Eqs. A.1–A.6) | — | Yes (embedding method) |

No scalability figure is printed; Sec. 6.3 (p. 15) describes the runtime curves in text only.

## 8. Baselines

**Prediction level:** the paper defines **no baseline for *f_s*** (no persistence or mean model). The only comparison is among DT/RF/GB/XGBoost, and only the winner's numbers are reported (p. 10–11).

**Decision level** (Sec. 5.1, p. 11). These are the baselines in the paper. In all of them an irrigation event delivers a fixed 90 min: w_s = q_s·T.

| Baseline | Definition (p. 11) |
|---|---|
| Fixed-Interval Irrigation | constant volume on a fixed schedule, ignoring soil state |
| Hysteresis Threshold Control | irrigate when the current sensor reading is below a crop-specific threshold |
| Predictive Threshold Control | irrigate if either the current moisture or the model's do-nothing forecast f_s(x, w_s = 0) falls below the threshold |
| Original (Historical) | outcome of the historical action (shown in Fig. 8, p. 13) |

## 9. Points that look odd or suspicious

1. **F1-Macro is higher than Accuracy** in Sectors 1, 2 and 5 (0.97 vs 0.95, 0.97 vs 0.96, 0.98 vs 0.95; Table 3). This is possible, but unusual with heavy class imbalance (Fig. 5). It may mean that F1 and Accuracy were computed differently: for example on different class granularities, as a per-fold average versus pooled predictions, or with 'macro' over the classes present in each fold only.
2. **The CV is not chronological and the target is a 24-h forward mean.** With random 3-day blocks, about one third of each block's rows (the last 24 h of 72 h) have target windows that reach into the next block, which may be in the training fold. The paper's R² is therefore probably optimistic for real forecasting.
3. **The 3-day block size was chosen by maximising Macro-F1 on the same CV** (p. 10). That is a selection on the evaluation protocol itself.
4. **`water_vol_to_24h` is realised future irrigation.** In the historical data it was produced by hysteresis control reacting to the moisture inside the target window (pp. 7, 11). So it is partly *caused by* the target (feedback / reverse causality). It is legitimate as the decision variable in the MILP, but its learned effect is confounded.
5. **Fig. 7 ranks `ec` first.** EC is not a direct physical driver of VWC, yet the paper cites Pearson r > 0.8. Possible reasons: EC tracking moisture through the probe's physics, or a sector/season proxy.
6. **Date range.** The paper says "from March 2025 to October 2025, for a total of approximately 200 days" (p. 7). The dataset docs say 2025-02-09 to 2025-09-27 (checked in DATA_AUDIT.md).

## 10. Open questions (needed for reproduction, not stated in the paper)

| # | Question | Default we will take (see ASSUMPTIONS.md) |
|---|---|---|
| Q1 | XGBoost hyperparameters | xgboost defaults + monotone constraint on water_vol_to_24h (A-05) |
| Q2 | Number of CV folds, stratification label, block-to-fold assignment, seed | 5 folds; groups = 3-day blocks; label = agronomic class of each row's target; `StratifiedGroupKFold(shuffle=True, seed 42)` (A-06) |
| Q3 | Metric aggregation over folds (mean of folds vs pooled out-of-fold) | report both; pooled out-of-fold is primary for comparison with Table 3 (A-07) |
| Q4 | Class granularity for F1/Accuracy (5 classes vs 15 subclasses) | 5 macro classes, Table 2 thresholds (A-08) |
| Q5 | Exact feature list | the 15 features of Fig. 7 (A-02) |
| Q6 | Whether windows are counted in rows or clock time; whether t is included; minimum window coverage | Audit: the published files count **rows**, include row t, and need no minimum coverage. Use the published target (A-04); reviewer to confirm |
| Q7 | Interpolation limit for soil sensors | as in the published preprocessed files (authors' code: 2 steps) (A-01) |
| Q8 | Whether pH/EC error codes (16-bit overflow values) were removed | keep as published (paper does not mention filtering them) (A-09) |
| Q9 | Flow rate used for Sector 5 water features (paper Eq. 14: 0.4 L/min) | Audit: the published files use 1.1 L/min (A-10) |
| Q10 | Which "test set" was used in the sensitivity analysis (p. 10) | not needed for reproduction |
| Q11 | The exact data version used by the paper (date range differs; Sector 3 coverage in Fig. 4 differs from the published files) | use the published preprocessed files (A-01) |
| Q12 | Versions of scikit-learn / xgboost | not needed; ours pinned in requirements.txt |
| Q13 | Whether MAE is in % VWC | assume % VWC |
