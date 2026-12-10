// Document 2: standalone research manuscript on ET-level-F1 (our selected best method).
// Strictly no performance comparison with the source paper, a reproduction, other models or baselines.
// Every table number is read from evidence.json (export_json.py); refit figures are labelled.
"use strict";
const path = require("path");
const L = require("./lib");
const { EV, P, H1, H2, H3, bullets, numbered, table, caption, figure, titlePage, tocPage, makeDoc, save,
  eq, mr, frac, sub, sup, subsup, sum, br, sqrt, f3, f2, f1, sgn, AlignmentType } = L;

const S = [1, 2, 3, 4, 5];
const PF = "reports/paper/figures/";
const F = "reports/academic_docs/figures/";
const C = (s, m) => EV.cmp.find((r) => r.sector === s && r.metric === m);
const ms = (s, m) => `${f3(C(s, m).et_mean)} ± ${f3(C(s, m).et_sd)}`;
const OV = EV.overall;
const ov = (m) => `${f3(OV[m].mean)} ± ${f3(OV[m].std)}`;
const ds = (s) => EV.dataset.find((r) => r.sector === `S${s}`);
const rg = (s, col) => EV.ranges.find((r) => r.sector === s && r.column === col);
const sens = (s, m) => EV.sens.find((r) => r.sector === s && r.minutes === m);
const share = (s, series, c) => EV.class_shares.find((r) => r.sector === s && r.series === series && r.class === c).share_pct;
const CLS = ["Danger", "Stress", "Optimal", "Excess", "Saturation"];
const shapG = EV.shap_global.slice().sort((a, b) => b.mean_abs_shap_unweighted_over_sectors - a.mean_abs_shap_unweighted_over_sectors);
const shapS = (s) => EV.shap_by_sector.filter((r) => r.sector === s).sort((a, b) => b.mean_abs_shap - a.mean_abs_shap);
const shapSF = (s, f) => EV.shap_by_sector.find((r) => r.sector === s && r.feature === f).mean_abs_shap;
const lowShap = shapG.filter((r) => r.mean_abs_shap_unweighted_over_sectors < 0.01).map((r) => `\`${r.feature}\``);
const ex = (s) => EV.extra.find((r) => r.sector === s);
const fs0 = (s) => EV.fold_sizes.find((r) => r.sector === s);
const hy = (s) => EV.hyper.find((r) => r.sector === s);
const h0 = (s) => EV.fold0.find((r) => r.sector === s);
const ratio = (s) => C(s, "RMSE").et_mean / C(s, "MAE").et_mean;
const THR = { 1: [20, 40, 60, 80], 2: [20, 40, 60, 80], 3: [30, 60, 80, 90], 4: [40, 80, 90, 95], 5: [35, 70, 90, 95] };
const CROP = { 1: "Tomato; sandy clay loam", 2: "Tomato; sandy clay loam", 3: "Tomato; soilless pot", 4: "Zucchini; sandy clay loam", 5: "Blueberry; sandy clay loam" };

// equation helpers
const y = (i) => sub([mr("y")], [mr(i)]);
const yh = (i) => sub([mr("ŷ")], [mr(i)]);
const abs = (c) => [mr("|"), ...c, mr("|")];

const body = [
  ...titlePage("Per-Sector Extremely Randomized Trees with Past-Only Features for Predicting a Moving-Window Soil-Moisture Target in a Multi-Sector Irrigation Dataset",
    "",
    ["FarmGuard-IS machine-learning component, AquaGuard Egypt graduation project",
      "Computer & Communications Engineering, final-year project",
      "Manuscript prepared for supervisor review, 10 December 2026"]),

  // ------------------------------------------------------------- abstract
  new L.d.Paragraph({ children: [new L.d.TextRun({ text: "Abstract", bold: true, size: 26 })], spacing: { after: 120 } }),
  P(`Irrigation scheduling under a limited water supply needs a model of how soil moisture responds to the current state of a field and to the water that will be applied. This study develops and evaluates such a model on a public five-sector precision-irrigation dataset (February–September 2025; 10-min resolution) containing soil moisture, irrigation-actuator logs and reanalysis weather. The prediction target is the dataset's published moving-window target: for each row, the mean volumetric water content over that row and the next 143 rows of the sector's file. We propose ET-level-F1, one Extremely Randomized Trees (Extra Trees) regressor per sector, fed with the 15 published inputs and 21 additional features computed from past values only. The added features cover moisture lags, rolling statistics, irrigation history, cyclical time encodings and lagged weather. Hyperparameters are tuned by nested cross-validation with a Tree-structured Parzen Estimator (30 trials per outer fold). Accuracy is estimated with grouped 5-fold cross-validation over 3-day blocks, stratified on agronomic moisture class and repeated with five seeds. Averaged over the five sectors, the mean absolute error (MAE) is ${ov("MAE")} % VWC, the root-mean-square error is ${ov("RMSE")} % VWC and R² is ${ov("R2")} (mean ± standard deviation over seeds). Per sector, MAE ranges from ${f3(C(2, "MAE").et_mean)} to ${f3(C(3, "MAE").et_mean)} % VWC and class-level macro-F1 from ${f3(C(3, "F1_macro").et_mean)} to ${f3(C(5, "F1_macro").et_mean)}. SHAP analysis shows that seasonal position and the last 6–24 h of moisture drive most predictions. A sensitivity analysis shows that the predicted response to added irrigation rises with the added water in three sectors but is close to zero, and often negative, in the other two. These are cross-validation estimates in which neighbouring blocks share target readings, so they are optimistic. The model is conditional on the planned irrigation volume and is not yet suitable for choosing irrigation volumes in every sector.`),
  P("**Keywords:** soil moisture prediction; precision irrigation; extremely randomized trees; feature engineering; nested cross-validation; grouped cross-validation; SHAP; sensitivity analysis", { align: AlignmentType.LEFT }),
  ...tocPage(),

  // ------------------------------------------------------------- 1
  H1("1 Introduction", { newPage: true }),
  P("Agriculture is the largest consumer of fresh water, and in water-scarce regions irrigation must be planned against a limited and sometimes interrupted supply. Precision irrigation replaces fixed schedules with decisions based on the measured state of the soil. Its central difficulty is anticipation. A controller that reacts only to the current reading cannot weigh the needs of several sectors against one another; it needs an estimate of how moisture will evolve over the coming period, given the water it plans to apply."),
  P("Data-driven models can provide that estimate when a field has been instrumented for long enough. Their development faces several challenges. Field sensor series are irregular: low-power probes report only on change, readings drop out, and cleaning leaves gaps. Sectors differ in crop, soil and irrigation hardware, so one model rarely fits all. Samples close in time are strongly correlated, so random cross-validation overstates accuracy. Finally, irrigation in historical data was itself triggered by falling moisture. The learned effect of water therefore mixes the physical response with the controller's behaviour."),
  P("Adamo et al. [1] released a public dataset [2] from a five-sector precision-irrigation trial, together with a preprocessed table per sector that pairs the current state of each sector with a moving-window mean of future soil moisture and the water planned over the same window. This table makes it possible to study the prediction problem in isolation. In this work we use it to develop and evaluate a per-sector regression model of the moving-window moisture target."),
  P("**Objectives.** The study pursues four objectives: (i) build a per-sector model of the published moving-window target that uses only information available at prediction time, apart from the planned irrigation volume; (ii) estimate its accuracy with a fully specified, repeated grouped cross-validation, with hyperparameters tuned only inside training folds; (iii) explain which inputs drive its predictions; and (iv) characterise how its predictions respond to changes in planned irrigation, the property that decides whether it can support irrigation decisions."),
  P("**Approach and contributions.** We implemented and evaluated ET-level-F1, a per-sector Extra Trees regressor [5] with 21 engineered features computed from past values only. The contributions of this work are:"),
  ...numbered("n1", [
    "A reproducible per-sector modelling pipeline on a public dataset, with past-only features whose causality is verified by unit tests.",
    "A nested, multi-seed grouped cross-validation (125 outer folds per configuration) that reports every metric with its seed-to-seed spread.",
    "An interpretability analysis (TreeSHAP and impurity importance) and a sensitivity analysis of the predicted response to added irrigation. Together they show where the model is, and is not, physically consistent.",
    "A characterisation of the published target: its 144-row window spans exactly 24 h of clock time in only 0–60 % of the rows, depending on the sector. Results should therefore not be read as fixed-horizon forecasts.",
  ]),
  P("The study is part of FarmGuard-IS, the smart-irrigation component of the AquaGuard Egypt project. It establishes a documented baseline model on public data and makes no claim about field deployment."),

  // ------------------------------------------------------------- 2
  H1("2 Background and Related Concepts"),
  H2("2.1 Soil moisture and agronomic classes"),
  P("Soil moisture is expressed as volumetric water content (VWC): the volume of water per volume of soil, here as a percentage of the probe's relative 0–100 output. Agronomic interpretation uses four thresholds per soil type: permanent wilting point (PWP), management-allowed depletion point (MADP), field capacity (FC) and saturation point (SP). They divide the moisture axis into five classes: Danger (below PWP), Stress (PWP to MADP), Optimal (MADP to FC), Excess (FC to SP) and Saturation (above SP) [1]. We use these classes to report class-level accuracy alongside the continuous error."),
  H2("2.2 Decision trees and Extremely Randomized Trees"),
  P("A regression tree partitions the input space with axis-aligned splits and predicts the mean target of the training samples in each leaf. Single trees have low bias but high variance. Ensembles reduce variance by averaging many decorrelated trees: random forests [9] train each tree on a bootstrap sample and choose each split among a random subset of features. Extremely Randomized Trees (Extra Trees) [5] go further. Each tree is grown on the full training sample, and at every node a random cut-point is drawn for each candidate feature; the best of these random splits is kept. The extra randomisation reduces variance further at a small cost in bias, and training is fast because no optimal cut-point is searched. Tree ensembles need no feature scaling, capture non-linear interactions, and in scikit-learn [6] can handle missing values natively."),
  H2("2.3 Hyperparameter optimisation"),
  P("The Tree-structured Parzen Estimator (TPE) [10] is a sequential model-based optimiser. It models the density of hyperparameters that gave good and bad objective values and proposes the next trial where their ratio is most favourable. We use the TPE implementation of Optuna [11]."),
  H2("2.4 Cross-validation for dependent data"),
  P("Samples of a time series are not independent, so randomly assigning rows to folds lets a model be tested on rows almost identical to its training rows. Blocked or grouped cross-validation assigns contiguous blocks of time to folds to reduce this dependence [8]. It removes the dependence only if the information used by a sample, including its target window, does not reach across block boundaries; otherwise a buffer, or purge, between training and test blocks is needed [8]."),
  H2("2.5 SHAP values"),
  P("SHAP values [12] attribute a prediction additively to the input features, following the Shapley value of cooperative game theory. For tree ensembles, TreeSHAP [7] computes them exactly in polynomial time. Averaging the absolute SHAP value of a feature over many samples gives a global importance in the units of the target."),

  // ------------------------------------------------------------- 3
  H1("3 Dataset Description"),
  H2("3.1 Source and structure"),
  P("The data come from the Mendeley Data record of Adamo et al. [2] (DOI 10.17632/c837v6p8ph, licence CC BY 4.0). In the record's words, it was collected on a farm in Arnesano (Lecce, Italy) between February and September 2025. Five irrigation sectors were monitored, each with a soil probe (moisture, electrical conductivity, pH) and an irrigation valve logged at 1-min resolution. Weather and soil-temperature series come from the Open-Meteo historical API [4], which is based on ERA5 reanalysis [3], not from on-site sensors. We used the record's preprocessed table for each sector, `dataset_zone_{1..5}_preprocessed.csv`, unchanged. Each table is on a 10-min grid with gaps where the dataset authors' cleaning removed readings."),
  table({ widths: [700, 2100, 900, 1600, 1600, 1100, 1026], head: ["Sector", "Crop; soil", "Rows", "First row", "Last row", "PWP / MADP / FC / SP (% VWC)", "Rows with an exact 24-h window"],
    rows: S.map((s) => [`S${s}`, CROP[s], ds(s).rows.toLocaleString("en-US"), ds(s)["first row"].slice(0, 16), ds(s)["last row"].slice(0, 16), THR[s].join(" / "), `${f1(ds(s)["% rows where row i+144 is exactly 24 h later"])} %`]),
    align: ["l", "l", "r", "l", "l", "c", "r"] }),
  caption("Table", 1, "The five sectors. Rows, dates and the share of rows whose 144-row window spans exactly 24 h: `reports/tables/p5_dataset.csv`. Crop, soil and the class thresholds PWP, MADP, FC and SP: [1], Tables 1–2 (`configs/phase1.yaml`)."),
  H2("3.2 Variables"),
  table({ widths: [2600, 1100, 5326], head: ["Variable (column)", "Unit", "Description and role"], rows: [
    ["`soil_moisture`", "% VWC", "Probe reading at row i (cleaned and time-interpolated by the dataset authors). Input"],
    ["`ec`", "µS/cm", "Soil electrical conductivity at row i. Input. Contains some sensor error codes that the published files do not filter; kept as published"],
    ["`ph`", "pH", "Soil pH at row i. Input. Same caveat as `ec`"],
    ["`weather_temp`, `weather_humidity`", "°C, % RH", "Air temperature at 2 m and relative humidity (ERA5). Inputs"],
    ["`weather_rain`, `weather_pressure`", "mm, hPa", "Rainfall in the interval and surface pressure (ERA5). Inputs"],
    ["`weather_wind_speed`, `weather_radiation`", "km/h, W/m²", "Wind speed at 10 m and direct solar radiation (ERA5). Inputs"],
    ["`soil_temperature_0-7cm`, `soil_temperature_7-18cm`", "°C", "ERA5 soil temperature, 0–7 cm and the 7–28 cm band (column name retained from the source). Inputs"],
    ["`quarter`, `day_period`", "–", "Calendar quarter (1–3) and part of the day (0 = 05–12 h, 1 = 12–17 h, 2 = 17–21 h, 3 = 21–05 h), integer-coded in the files. Inputs"],
    ["`water_vol_past_4h`", "L", "Water applied over rows i−23 … i (valve minutes × 1.1 L/min). Input"],
    ["`water_vol_to_24h`", "L", "Water planned over rows i … i+143, the same window as the target. Input (the decision variable)"],
    ["`target_mean_24h`", "% VWC", "Mean of `soil_moisture` over rows i … i+143. **Target**"],
  ], align: ["l", "l", "l"] }),
  caption("Table", 2, "The 15 published input columns and the target, with units from the dataset's data dictionary (`Soil Moisture, … Dat/DATA_DICTIONARY.md`). Other columns of the files (`month`, `day`, `hour`, `irrigation_duration_minutes`, `target_point_24h`, `real_moisture_delta`) are not used."),
  H2("3.3 The target"),
  P("For row *i* of a sector's file, the target is the mean soil moisture over rows *i* to *i* + 143, row *i* included (Eq. 1). Because the 144-value window is counted in rows of the gapped file, not in clock time, it spans exactly 24 h only where the rows are contiguous: in 48.3 %, 60.1 %, 0 %, 30.1 % and 19.1 % of the rows of Sectors 1–5 (Table 1). The median span to row *i* + 144 is 24.7, 24.0, 335.7, 24.3 and 28.3 h, and the 90th percentile is 115–552 h (`reports/tables/p5_dataset.csv`). We therefore call it the *144-row window target* and do not interpret it as a next-day forecast."),
  table({ widths: [900, 1350, 1350, 1350, 1350, 1350, 1376], head: ["Sector", "Target min", "Target median", "Target max", "Target mean ± SD", "Moisture mean ± SD", "Planned water, median / max (L)"],
    rows: S.map((s) => { const t = rg(s, "target_mean_24h"), m = rg(s, "soil_moisture"), w = rg(s, "water_vol_to_24h");
      return [`S${s}`, f2(t.min), f2(t.median), f2(t.max), `${f2(t.mean)} ± ${f2(t.std)}`, `${f2(m.mean)} ± ${f2(m.std)}`, `${f1(w.median)} / ${f1(w.max)}`]; }),
    align: ["l", "r", "r", "r", "r", "r", "r"] }),
  caption("Table", 3, "Descriptive statistics per sector (% VWC unless stated): the target `target_mean_24h`, the current reading `soil_moisture` and the planned water `water_vol_to_24h`. Source: `reports/tables/00_preprocessed_column_ranges.csv` (computed on the published files)."),
  P("The sectors occupy different parts of the moisture scale. Sectors 1 and 2 are the driest, with target means of 32.22 and 25.32 % VWC. Sectors 3 and 4 are the wettest (77.87 and 76.51). Sector 5 has the widest spread (SD 27.03), because its season ends in a dry-down towards zero. Sector 3 has the fewest rows (1,118) and the longest windows. Figure 1 shows the soil-moisture series of every sector."),
  ...figure(PF + "fig4_dataset_soil_moisture.png", 5.2, 1, "Soil moisture (% VWC) of every row of the published preprocessed files, per sector, February–September 2025. Data only, no model. Source: `reports/paper/figures/fig4_dataset_soil_moisture.png`."),
  P("Figure 1 shows three features that shape the modelling problem: long gaps (for example in late April and early May in every sector), different moisture regimes per sector, and end-of-season dry-downs in Sectors 1, 2, 4 and 5, where the moisture declines slowly and steadily after irrigation stops."),

  // ------------------------------------------------------------- 4
  H1("4 Data Preprocessing and Feature Engineering"),
  H2("4.1 Cleaning, missing values, outliers and encoding"),
  P("The published files already contain the dataset authors' cleaning: resampling to 10 min, interpolation of sparse sensor readings, range clipping of soil moisture to 0–100 %, rolling-median spike removal and truncation of trailing flat lines [1], [2]. Our pipeline adds no further cleaning, removes no outliers and drops no rows, so every row of every file is a sample. Missing input values are left as missing; Extra Trees in scikit-learn 1.9.1 routes them natively at each split, so no imputation is used. No scaling is applied, because tree splits are invariant to monotone transformations of the inputs. The calendar inputs `quarter` and `day_period` are already integer-coded in the files and are used as ordinal numbers. The target is used untransformed (the *level* target): the model predicts the window mean directly."),
  H2("4.2 Past-only feature engineering"),
  P("To give the model a description of recent history, 21 features are computed from past values only (feature set F1 = the 15 published inputs plus these 21). They are built on a regular 10-min grid derived from the published rows; grid bins without a published row are missing. Every feature of bin *t* uses bins ≤ *t* only, and a unit test (`tests/`) checks that changing future values leaves the features unchanged. Notation: *m*(*t*) is the moisture reading in bin *t*; the “last reading at *t* − *h*” is the most recent reading in [*t* − *h* − 2 h, *t* − *h*], carried forward at most 2 h; 1 h = 6 bins. Table 4 defines the features."),
  table({ widths: [3000, 6026], head: ["Feature", "Definition"], rows: [
    ["`sm_lag_1h`, `sm_lag_3h`, `sm_lag_6h`, `sm_lag_24h`", "Last reading at t − 1, 3, 6 and 24 h"],
    ["`sm_diff_1h`, `sm_diff_6h`, `sm_diff_24h`", "m(t) − `sm_lag_{h}`"],
    ["`sm_mean_6h`", "Mean of the readings in the 36 bins ending at t (at least 1 reading)"],
    ["`sm_mean_24h`, `sm_min_24h`, `sm_max_24h`", "Mean, minimum and maximum of the readings in the 144 bins ending at t (at least 3 readings)"],
    ["`sm_trend_6h`", "(mean of bins t−17 … t − mean of bins t−35 … t−18) / 3, in % VWC per hour"],
    ["`hours_since_irrigation`", "Hours since the last bin ≤ t with applied water > 0, capped at 240 h (240 if none)"],
    ["`water_vol_past_24h`", "Litres applied in the 144 bins ending at t (valve minutes × 1.1 L/min, the flow rate of the published volumes)"],
    ["`hour_sin`, `hour_cos`", "sin and cos of 2π · (hour + minute/60) / 24"],
    ["`doy_sin`, `doy_cos`", "sin and cos of 2π · day-of-year / 365.25"],
    ["`temp_mean_24h`, `radiation_mean_24h`, `rain_mean_24h`", "Mean over 144 bins of the weather series lagged by 1 h (at least 6 values), so that no hourly reanalysis value after t is used"],
  ], align: ["l", "l"] }),
  caption("Table", 4, "The 21 past-only features of F1 (implementation: `src/features/engineered.py`; settings in `configs/phase2.yaml` and `configs/phase4.yaml`; the earliest time any feature reads is t − 26 h)."),
  H2("4.3 Agronomic classes and data splitting"),
  P("For stratification and for the class-level metrics, both the target and the prediction are mapped onto the five agronomic classes with each sector's thresholds (Table 1), using left-closed intervals. The data are split by grouped cross-validation (Section 5.5): each sector's rows are divided into consecutive 3-day blocks counted from its first timestamp, and whole blocks are assigned to folds."),

  // ------------------------------------------------------------- 5
  H1("5 Proposed Methodology"),
  H2("5.1 Overall system architecture"),
  P("Figure 2 shows the implemented pipeline. (1) For each sector, the published preprocessed table supplies the 15 inputs, the planned water volume and the target. (2) The feature builder places the rows on a regular 10-min grid and computes the 21 past-only features. (3) The resulting 36-column matrix keeps missing values and is not scaled; the agronomic class of the target is attached for stratification. (4) One Extra Trees regressor per sector maps the 36 inputs to a predicted window mean in % VWC. (5) A nested grouped cross-validation tunes the hyperparameters inside each training fold and refits the best setting. (6) Predictions on the held-out folds are scored with continuous and class-level metrics and aggregated over folds and seeds. (7) For interpretation, models are refitted with the recorded hyperparameters to compute sensitivity curves and SHAP values."),
  ...figure(F + "D2_architecture.png", 6.3, 2, "Architecture of the ET-level-F1 pipeline, from the published per-sector files to evaluated predictions and interpretation. Drawn from the implementation (`src/models/phase4.py`, `src/models/zoo.py`, `src/evaluation/p09_reports.py`)."),
  H2("5.2 Model architecture"),
  P("ET-level-F1 consists of five independent models, one per sector *s* ∈ {1, …, 5}, each trained only on that sector's rows. Each model is an ensemble of *B* regression trees (`ExtraTreesRegressor`). A tree is grown top-down on the whole training sample (no bootstrap). At each node, a random subset of the 36 features is drawn (`max_features` as a fraction); for each drawn feature, a cut-point is sampled uniformly between its minimum and maximum in the node; and the candidate split with the largest reduction of squared error is kept. Growth stops at `max_depth` or when a split would leave fewer than `min_samples_leaf` samples in a child. A leaf predicts the mean target of its training samples, and the ensemble prediction is the average over the *B* trees. Missing values are sent to the child that gives the better split. No monotone constraint is imposed on any input, including the planned water volume."),
  H2("5.3 Mathematical formulation"),
  P("Let *m*_{s,i} be the soil-moisture reading in row *i* of sector *s*. The target of row *i* is"),
  eq([sub([mr("ȳ")], [mr("s,i")]), mr("="), frac([mr("1")], [mr("144")]), sum([sub([mr("m")], [mr("s,i+k")])], [mr("k=0")], [mr("143")])], 1),
  P("where indices count rows of the file. Let **x**_{s,i} ∈ ℝ^{36} be the input vector of row *i*: the 15 published inputs, including the planned water volume *w*_{s,i} = `water_vol_to_24h`, and the 21 features of Table 4. The model of sector *s* is an ensemble of *B* trees *T*_{b}:"),
  eq([sub([mr("ŷ")], [mr("s,i")]), mr("="), sub([mr("f")], [mr("s")]), br([sub([mr("x")], [mr("s,i")])]), mr("="), frac([mr("1")], [mr("B")]), sum([sub([mr("T")], [mr("b")]), br([sub([mr("x")], [mr("s,i")])])], [mr("b=1")], [mr("B")])], 2),
  P("Each tree predicts the mean target of the training samples in the leaf ℓ(**x**) that **x** falls into, *T*_{b}(**x**) = mean{ȳ_{j} : **x**_{j} ∈ ℓ(**x**)}. At a node with sample set *N*, a candidate split on feature *j* at a random cut-point *c* ~ U(min_{N} x_{j}, max_{N} x_{j}) divides *N* into *N*_{L} and *N*_{R}. Among the candidates, the split that maximises the decrease of the squared-error impurity is chosen:"),
  eq([mr("Δ"), mr("="), sub([mr("Var")], [mr("N")]), mr("−"), frac([abs([sub([mr("N")], [mr("L")])])].flat(), [abs([mr("N")])].flat()), sub([mr("Var")], [sub([mr("N")], [mr("L")])]), mr("−"), frac(abs([sub([mr("N")], [mr("R")])]), abs([mr("N")])), sub([mr("Var")], [sub([mr("N")], [mr("R")])])], 3),
  P("This is the squared-error loss of the fitting procedure; there is no gradient-based optimisation. The hyperparameters θ = (*B*, `max_depth`, `min_samples_leaf`, `max_features`) are chosen inside each outer training fold by minimising the mean absolute error over three inner folds *k*:"),
  eq([sup([mr("θ")], [mr("*")]), mr("="), sub([mr("arg min")], [mr("θ")]), frac([mr("1")], [mr("3")]), sum([sub([mr("MAE")], [mr("k")]), br([mr("θ")])], [mr("k=1")], [mr("3")])], 4),
  P("On the *n* rows of an outer test fold, with errors *e*_{i} = ŷ_{i} − ȳ_{i}, the continuous metrics are"),
  eq([mr("MAE"), mr("="), frac([mr("1")], [mr("n")]), sum(abs([sub([mr("e")], [mr("i")])]), [mr("i=1")], [mr("n")]), mr(",   RMSE"), mr("="), sqrt([frac([mr("1")], [mr("n")]), sum([subsup([mr("e")], [mr("i")], [mr("2")])], [mr("i=1")], [mr("n")])]), mr(",   Bias"), mr("="), frac([mr("1")], [mr("n")]), sum([sub([mr("e")], [mr("i")])], [mr("i=1")], [mr("n")])], 5),
  eq([sup([mr("R")], [mr("2")]), mr("="), mr("1"), mr("−"), frac([sum([subsup([mr("e")], [mr("i")], [mr("2")])], [mr("i=1")], [mr("n")])], [sum([sup([br([sub([mr("ȳ")], [mr("i")]), mr("−"), mr("μ")])], [mr("2")])], [mr("i=1")], [mr("n")])])], 6),
  P("where μ is the mean target of the fold, together with the maximum absolute error max_{i} |*e*_{i}|. With *c*(·) the agronomic class, accuracy is the share of rows with *c*(ŷ_{i}) = *c*(ȳ_{i}). F1-macro averages the per-class F1 over the set 𝒞 of classes present in the target or the prediction of the fold, with per-class precision *P*_{c} and recall *R*_{c}:"),
  eq([sub([mr("F1")], [mr("macro")]), mr("="), frac([mr("1")], [abs([mr("𝒞")])].flat()), sum([frac([mr("2"), sub([mr("P")], [mr("c")]), sub([mr("R")], [mr("c")])], [sub([mr("P")], [mr("c")]), mr("+"), sub([mr("R")], [mr("c")])])], [mr("c∈𝒞")], [])], 7),
  P("Scores are aggregated in two steps: a seed's value is the mean of its five outer-fold scores, and we report the mean ± standard deviation of the five seed values; the “mean over sectors” is unweighted. For the sensitivity analysis, the planned water of every row is raised by Δ*w* = *q* · *t*, with *q* = 1.1 L/min and *t* ∈ {10, 30, 60, 120, 180} min, and the predicted change is"),
  eq([sub([mr("Δ")], [mr("VWC")]), mr("="), sub([mr("f")], [mr("s")]), br([mr("x"), mr(", "), mr("w"), mr("+"), mr("Δw")]), mr("−"), sub([mr("f")], [mr("s")]), br([mr("x"), mr(", "), mr("w")])], 8),
  P("Finally, TreeSHAP decomposes each prediction additively, *f*_{s}(**x**) = φ_{0} + Σ_{j} φ_{j}(**x**). The global importance of feature *j* is the unweighted mean over sectors of the per-sector mean absolute SHAP value:"),
  eq([sub([mr("I")], [mr("j")]), mr("="), frac([mr("1")], [mr("5")]), sum([frac([mr("1")], [sub([mr("n")], [mr("s")])]), sum(abs([sub([mr("φ")], [mr("j")]), br([sub([mr("x")], [mr("s,i")])])]), [mr("i=1")], [sub([mr("n")], [mr("s")])])], [mr("s=1")], [mr("5")])], 9),
  H2("5.4 Hyperparameter configuration"),
  P("Table 5 lists every setting of the model and of its tuning. Values marked “searched” were chosen per outer fold by Eq. (4); Table 6 gives the chosen values. All other settings are scikit-learn 1.9.1 defaults, read from the installed library."),
  table({ widths: [2300, 2700, 4026], head: ["Parameter", "Value", "Technical description"], rows: [
    ["Estimator", "`ExtraTreesRegressor` (scikit-learn 1.9.1)", "Extremely randomized trees for regression [5], one model per sector"],
    ["`n_estimators` (B)", "Searched: {100, 150, …, 500}", "Number of trees averaged in Eq. (2)"],
    ["`max_depth`", "Searched: integers 3–16", "Maximum depth of each tree"],
    ["`min_samples_leaf`", "Searched: integers 1–50, log scale", "Minimum number of training samples in a leaf"],
    ["`max_features`", "Searched: [0.3, 1.0] (fraction)", "Fraction of the 36 features drawn as split candidates at each node"],
    ["`criterion` (loss)", "`squared_error` (default)", "Impurity of Eq. (3); the leaf value is the mean"],
    ["`bootstrap`", "False (default)", "Every tree sees the whole training fold"],
    ["`min_samples_split`", "2 (default)", "Minimum samples needed to split a node"],
    ["`max_leaf_nodes`, `min_impurity_decrease`, `ccp_alpha`, `max_samples`", "None, 0.0, 0.0, None (defaults)", "No leaf limit, no minimum gain, no cost-complexity pruning, no subsampling"],
    ["`monotonic_cst`", "None (default)", "No monotone constraint on any input"],
    ["`random_state`", "Outer seed (42, 43, 44, 45 or 46)", "Fixes the random cut-points and feature draws"],
    ["`n_jobs`", "1", "One thread per model (parallelism across folds instead)"],
    ["Missing values", "Native handling", "Raw inputs with NaN; no imputation, no scaling"],
    ["Target", "Level (`target_mean_24h`)", "Untransformed window mean"],
    ["Tuner", "Optuna 5.1.0, `TPESampler(seed = outer seed)`", "Tree-structured Parzen Estimator [10], [11], direction = minimise"],
    ["Trials per outer fold", "30 (all 125 outer folds completed 30)", "Tuning budget"],
    ["Inner validation", "`StratifiedGroupKFold(3, shuffle=True, random_state = seed)`", "On the outer training rows; same 3-day blocks and stratification"],
    ["Tuning objective", "Mean inner MAE (Eq. 4)", "Computed on the level scale in % VWC"],
    ["Learning rate, batch size, epochs, optimiser, dropout", "Not applicable", "Extra Trees are not trained by gradient descent"],
  ], align: ["l", "l", "l"] }),
  caption("Table", 5, "Model and tuning configuration of ET-level-F1. Sources: `src/models/zoo.py` (search space and estimator), `src/models/phase4.py` (nested CV and tuner), `configs/phase4.yaml` (trials, folds), `requirements.txt` (versions)."),
  table({ widths: [700, 1050, 1300, 1300, 1500, 1500, 1676], head: ["Sector", "Outer folds", "Trials per fold", "n_estimators", "max_depth", "min_samples_leaf", "max_features"],
    rows: S.map((s) => [`S${s}`, String(hy(s)["outer folds"]), hy(s)["trials per fold (min-max)"].replace("-", "–"), hy(s).n_estimators, hy(s).max_depth, hy(s).min_samples_leaf, hy(s).max_features]),
    align: ["l", "r", "c", "c", "c", "c", "c"] }),
  caption("Table", 6, "Hyperparameters chosen by the nested tuning: median [minimum, maximum] over the 25 outer folds (5 seeds × 5 folds) of each sector. Source: `reports/tables/p9_et_hyperparams_l0.csv`."),
  P(`The chosen settings favour deep trees (median depth 12–14) with very small leaves (median 1–2 samples) and a large share of features per split (median 0.79–0.96). In other words, the tuning prefers low-bias trees and relies on averaging for variance reduction. The models used for interpretation (Section 7.5) are refits with the recorded settings of seed 42, outer fold 0: ${S.map((s) => `S${s} (${h0(s).n_estimators}, ${h0(s).max_depth}, ${h0(s).min_samples_leaf}, ${f2(h0(s).max_features)})`).join("; ")}, given as (n_estimators, max_depth, min_samples_leaf, max_features).`),
  H2("5.5 Training procedure"),
  P("Training and evaluation follow a nested grouped cross-validation, run separately for each sector."),
  ...numbered("n2", [
    "**Blocks.** The sector's rows are divided into consecutive 3-day blocks counted from its first timestamp.",
    "**Outer folds.** Blocks are assigned to five folds with `StratifiedGroupKFold(5, shuffle=True, random_state = seed)`, stratified on the agronomic class of each row's target. This is repeated for the seeds 42, 43, 44, 45 and 46, giving 25 outer folds per sector and 125 in total.",
    "**Inner tuning.** Within the four training folds of an outer split, the training rows are divided again into three grouped, stratified inner folds. Optuna runs 30 TPE trials; each trial fits a model on two inner folds, predicts the third, and is scored by the mean inner MAE (Eq. 4).",
    "**Refit and test.** The best trial's hyperparameters are refitted on the whole outer training fold and used to predict the outer test fold. Predictions and metrics are saved per outer fold (`data/interim/phase4/L0/`).",
    "**Aggregation.** Metrics are averaged over the five folds of each seed, then reported as mean ± standard deviation over the five seeds.",
  ]),
  P(`Outer training folds hold ${S.map((s) => `${fs0(s).train_rows_min.toLocaleString("en-US")}–${fs0(s).train_rows_max.toLocaleString("en-US")}`).join(", ")} rows and outer test folds ${S.map((s) => `${fs0(s).test_rows_min.toLocaleString("en-US")}–${fs0(s).test_rows_max.toLocaleString("en-US")}`).join(", ")} rows in Sectors 1–5. No early stopping is used; the trial budget is fixed. **Model selection.** The configuration reported here (Extra Trees, level target, feature set F1) was selected before these runs, from 66 candidate configurations (16 regression algorithms × {level, change} target × {F0, F1}, plus a hybrid model × {F0, F1}). These were screened on the same cross-validation with seed 42 and 10 trials per fold, and the five best were rerun with 30 trials and five seeds; ET-level-F1 ranked first on the unweighted mean of the sector MAEs (\`reports/tables/phase4_final_rank.csv\`). Because selection used the same data, the reported accuracy includes a selection effect.`),

  // ------------------------------------------------------------- 6
  H1("6 Experimental Setup"),
  table({ widths: [2600, 6426], head: ["Item", "Setting"], rows: [
    ["Language and environment", "Python 3.11.7 in a project virtual environment (`.venv`), versions pinned in `requirements.txt`"],
    ["Libraries", "scikit-learn 1.9.1, Optuna 5.1.0, NumPy 2.4.6, pandas 3.1.2, SHAP 0.51.0, matplotlib 3.11.2, joblib 1.6.0, PyYAML 6.0.4, pytest 9.2.0"],
    ["Hardware", "Laptop CPU with 4 physical cores (8 threads) and 15.8 GB RAM; one thread per model, outer folds run in parallel processes"],
    ["Data", "Five published preprocessed files, unchanged; 47,068 rows in total (Table 1)"],
    ["Splitting", "Nested grouped CV: outer 5 folds × 5 seeds over 3-day blocks, inner 3 folds (Section 5.5)"],
    ["Evaluation metrics", "MAE, RMSE, R², maximum absolute error and bias (% VWC); accuracy and F1-macro on the five agronomic classes (Eqs. 5–7)"],
    ["Interpretation", "Sensitivity (Eq. 8): out-of-fold refits of the 25 seed-42 fold models; TreeSHAP (path-dependent) on 500 random rows per sector (seed 42) and impurity importance, from one refit per sector on all rows with the seed-42, fold-0 settings"],
    ["Reproducibility", "All seeds set (Python, NumPy, estimator, sampler); configuration in `configs/phase4.yaml` and `configs/p09_reports.yaml`; results recorded in `data/interim/phase4/L0/tasks.jsonl` at git tag `v1.1-trackR`; every refit used for a figure reproduces the recorded predictions (Section 7.4)"],
  ], align: ["l", "l"] }),
  caption("Table", 7, "Experimental setup. Sources: `requirements.txt`, `configs/`, `reports/REVIEW_PACKET.md` (hardware), `reports/tables/p5_dataset.csv` (rows)."),

  // ------------------------------------------------------------- 7
  H1("7 Results and Performance Evaluation"),
  H2("7.1 Predictive accuracy"),
  P("Table 8 reports the accuracy of ET-level-F1 per sector and averaged over the sectors."),
  table({ widths: [1900, 1425, 1425, 1425, 1425, 1426], head: ["Sector", "F1-macro", "Accuracy", "MAE (% VWC)", "R²", "RMSE (% VWC)"],
    rows: [...S.map((s) => [`S${s}`, ms(s, "F1_macro"), ms(s, "Accuracy"), ms(s, "MAE"), ms(s, "R2"), ms(s, "RMSE")]),
      ["Mean (unweighted over sectors)", ov("F1_macro"), ov("Accuracy"), ov("MAE"), ov("R2"), ov("RMSE")]],
    align: ["l", "r", "r", "r", "r", "r"] }),
  caption("Table", 8, "Accuracy of ET-level-F1 under grouped 5-fold cross-validation over 3-day blocks. Each cell is the mean ± standard deviation over 5 seeds of the seed-level CV mean (mean of 5 outer-fold scores). Sources: `reports/tables/p9_et_l0.csv`; `reports/academic_docs/evidence/` (from the recorded task records)."),
  table({ widths: [1900, 1425, 1425, 1425, 1425, 1426], head: ["Sector", "F1-macro", "Accuracy", "MAE (% VWC)", "R²", "RMSE (% VWC)"],
    rows: [...S.map((s) => [`S${s}`, ...["F1_macro", "Accuracy", "MAE", "R2", "RMSE"].map((m) => `${f3(C(s, m).et_seed_min)} – ${f3(C(s, m).et_seed_max)}`)]),
      ["Mean (unweighted over sectors)", ...["F1_macro", "Accuracy", "MAE", "R2", "RMSE"].map((m) => `${f3(OV[m].min)} – ${f3(OV[m].max)}`)]],
    align: ["l", "r", "r", "r", "r", "r"] }),
  caption("Table", 9, "Range (lowest – highest) of the five seed-level CV means, per sector and metric."),
  table({ widths: [2600, 3213, 3213], head: ["Sector", "Maximum absolute error (% VWC)", "Bias = mean(ŷ − ȳ) (% VWC)"],
    rows: [...S.map((s) => [`S${s}`, `${f3(ex(s).max_abs_err_mean)} ± ${f3(ex(s).max_abs_err_std)}`, `${sgn(ex(s).bias_mean)} ± ${f3(ex(s).bias_std)}`]),
      ["Mean (unweighted over sectors)", `${f3(OV.max_abs_err.mean)} ± ${f3(OV.max_abs_err.std)}`, `${sgn(OV.bias.mean)} ± ${f3(OV.bias.std)}`]],
    align: ["l", "r", "r"] }),
  caption("Table", 10, "Maximum absolute error and bias per outer fold, averaged as in Table 8 (mean ± SD over 5 seeds). Source: `reports/academic_docs/evidence/et_l0_extra_metrics_by_sector.csv` (from the recorded task records)."),
  P(`Across sectors, the mean MAE is ${ov("MAE")} % VWC and R² is ${ov("R2")}. Four sectors (1, 2, 4, 5) reach R² between ${f3(C(4, "R2").et_mean)} and ${f3(C(2, "R2").et_mean)} with MAE between ${f3(C(2, "MAE").et_mean)} and ${f3(C(5, "MAE").et_mean)} % VWC. Sector 3, with 1,118 rows and the longest windows, has the highest MAE (${f3(C(3, "MAE").et_mean)}) and the lowest R² (${f3(C(3, "R2").et_mean)}). The seed-to-seed spread is small compared with the differences between sectors (Table 9), so the sector ranking does not depend on the seed. Class-level accuracy is 0.830–0.972, but F1-macro is clearly lower than accuracy in Sectors 2, 3 and 4 (for example ${f3(C(4, "F1_macro").et_mean)} vs ${f3(C(4, "Accuracy").et_mean)} in Sector 4): the rare classes are predicted less well than the frequent ones. RMSE is ${f1(Math.min(...S.map(ratio)))}–${f1(Math.max(...S.map(ratio)))} times the MAE, and the maximum absolute error per fold is 7.7–13.3 % VWC (Table 10), so the error distribution has a heavy tail. The bias is small in Sectors 1, 2 and 4 (within ±0.13 % VWC). The model over-predicts on average in Sector 5 (${sgn(ex(5).bias_mean)}) and under-predicts in Sector 3 (${sgn(ex(3).bias_mean)}). Figure 3 summarises the five metrics.`),
  ...figure(PF + "figS4_et_metrics_per_sector.png", 6.3, 3, "Five accuracy metrics of ET-level-F1 per sector: bars = mean over 5 seeds, error bars = ± one standard deviation. Grouped 3-day-block CV. Source: `reports/paper/figures/figS4_et_metrics_per_sector.png`."),
  H2("7.2 Predicted versus observed target"),
  ...figure(PF + "figS3_et_pred_vs_target.png", 6.3, 4, "Out-of-fold predictions of ET-level-F1 against the target, seed 42, one panel per sector (n = number of rows); both axes in % VWC; line y = x. Recorded predictions, no refit. Source: `reports/paper/figures/figS3_et_pred_vs_target.png`."),
  P("Figure 4 shows that most predictions lie close to the identity line over each sector's moisture range. The visible departures are not random scatter: they form horizontal runs in which the prediction stays near the current moisture level (about 40–48 % VWC in Sectors 1, 2 and 5) while the target is much lower. These rows lie just before a gap in the file or the end of the irrigation season (Sector 1 in mid-April and on 13 July, Sector 2 on 26–29 June, Sector 5 on 1–2 September). Their 144-row window crosses the gap into a much drier period, and the inputs at row *i* carry little sign of the drop. This is the source of the heavy error tail in Table 10. In Sector 4 a separate cluster of over- and under-predictions appears at the high end of the moisture range."),
  H2("7.3 Agronomic-class distribution"),
  ...figure(PF + "fig5_class_distribution.png", 6.0, 5, "Agronomic-class shares per sector: the target over all rows (top) and ET-level-F1's out-of-fold predictions pooled over 5 seeds (bottom). Recorded predictions, no refit. Source: `reports/paper/figures/fig5_class_distribution.png`."),
  table({ widths: [800, 3226, 1000, 1000, 1000, 1000, 1000], head: ["Sector", "Series", ...CLS],
    rows: S.flatMap((s) => [[`S${s}`, "Target", ...CLS.map((c) => f1(share(s, "target", c)))], ["", "ET-level-F1 (out-of-fold)", ...CLS.map((c) => f1(share(s, "ET-level-F1 (out-of-fold)", c)))]]),
    align: ["l", "l", "r", "r", "r", "r", "r"] }),
  caption("Table", 11, "Class shares (%) of the target and of the out-of-fold predictions. Source: `reports/tables/p9_class_shares.csv`."),
  P("The class mix differs strongly between sectors: Danger dominates Sector 2 (60.5 %), Stress dominates Sectors 1, 4 and 5, and Sector 3 is the only sector with a substantial Saturation share (20.2 %; Sector 4: 0.1 %). In Sectors 1, 2, 4 and 5 the predicted shares are within 3.2 percentage points of the target shares in every class. In Sector 3 the model under-predicts Saturation (11.9 % vs 20.2 %) and over-predicts Excess (28.1 % vs 23.3 %) and Optimal (60.0 % vs 55.7 %). This shrinkage towards the middle of the range is typical of averaging ensembles when extreme values are rare."),
  H2("7.4 Sensitivity to the planned irrigation volume"),
  ...figure(PF + "fig6_sensitivity.png", 6.3, 6, "Predicted change of the target, Δ_{VWC} (% VWC, Eq. 8), when the planned water is increased by +10 … +180 min at 1.1 L/min (+11 … +198 L), one panel per sector. Boxes = quartiles, whiskers = 1.5 IQR, diamonds = means, outliers not drawn; y-axis scales differ between panels. Refit: the 25 seed-42 fold models refitted with their recorded hyperparameters; each row is scored by the model of the fold in which it is a test row. Source: `reports/paper/figures/fig6_sensitivity.png`."),
  table({ widths: [700, 1665, 1665, 1665, 1665, 1666], head: ["Sector", "+10 min", "+30 min", "+60 min", "+120 min", "+180 min"],
    rows: S.map((s) => [`S${s}`, ...[10, 30, 60, 120, 180].map((m) => { const r = sens(s, m); return `${sgn(r.median)} [${sgn(r.q1)}, ${sgn(r.q3)}]\n< 0: ${f1(r.share_negative_pct)} %`; })]),
    align: ["l", "c", "c", "c", "c", "c"] }),
  caption("Table", 12, "Median [first quartile, third quartile] of Δ_{VWC} (% VWC) and the share of rows with a negative predicted change. Source: `reports/tables/p9_sensitivity_boxstats.csv`."),
  P(`The refitted fold models reproduce the recorded out-of-fold predictions exactly (maximum absolute difference ${EV.identity_et_max.toExponential(1)} % VWC over ${EV.identity_et_n} fold models), so Figure 6 describes the evaluated models. In Sectors 1, 2 and 5 the median predicted change rises with the added water: from +0.434 to +3.679 % VWC in Sector 1, from +0.198 to +1.483 in Sector 2 and from +0.220 to +1.006 in Sector 5. In Sectors 2 and 5 the rise flattens beyond +60 min. In Sectors 3 and 4 the median change stays close to zero (Sector 3: −0.008 to +0.190; Sector 4: 0.000 to +0.029). Because the model has no monotone constraint, more water lowers the prediction for part of the rows: 13.4–27.0 % of the rows in Sectors 1, 2 and 5, and 38.2–53.8 % (Sector 3) and 42.4–53.6 % (Sector 4) in the other two. As fitted, the model's response to planned water is physically consistent on the median in three sectors and not in two.`),
  H2("7.5 Feature importance"),
  ...figure(PF + "fig7_shap_global.png", 4.2, 7, `Global feature importance of ET-level-F1: mean |SHAP| (% VWC) per feature, unweighted mean over the five sectors (Eq. 9). Refit: one model per sector on all rows with the recorded settings of seed 42, outer fold 0; path-dependent TreeSHAP on 500 random rows per sector (Sector 3: 500 of 1,118). Maximum additivity error ${EV.additivity_et_max.toExponential(1)} % VWC. Source: \`reports/paper/figures/fig7_shap_global.png\`.`),
  table({ widths: [900, 4500, 3626], head: ["Rank", "Feature", "Mean |SHAP| (% VWC)"],
    rows: shapG.slice(0, 10).map((r, i) => [String(i + 1), `\`${r.feature}\``, f3(r.mean_abs_shap_unweighted_over_sectors)]), align: ["c", "l", "r"] }),
  caption("Table", 13, "The ten features with the largest global mean |SHAP|. Source: `reports/tables/p9_shap_global.csv`."),
  P(`Two groups of features dominate (Figure 7, Table 13): calendar position (\`doy_sin\`, \`quarter\`, \`doy_cos\`) and recent moisture history (\`sm_max_24h\`, \`sm_mean_6h\`, \`sm_mean_24h\`). They are followed by the current reading \`soil_moisture\` (${f3(shapG.find((r) => r.feature === "soil_moisture").mean_abs_shap_unweighted_over_sectors)}) and the planned water volume \`water_vol_to_24h\` (${f3(shapG.find((r) => r.feature === "water_vol_to_24h").mean_abs_shap_unweighted_over_sectors)}, rank ${shapG.findIndex((r) => r.feature === "water_vol_to_24h") + 1}). The most important feature differs by sector: ${S.map((s) => `S${s} \`${shapS(s)[0].feature}\` (${f2(shapS(s)[0].mean_abs_shap)})`).join(", ")}. The planned water matters most in Sector 3 (mean |SHAP| ${f3(shapSF(3, "water_vol_to_24h"))}) and least in Sector 4 (${f3(shapSF(4, "water_vol_to_24h"))}). ${lowShap.length} inputs receive almost no weight (global mean |SHAP| below 0.01 % VWC): ${lowShap.join(", ")}.`),
  ...figure(PF + "figS1_et_shap_summary.png", 6.3, 8, "SHAP summary per sector (top 15 features): each point is one row; horizontal position = SHAP value (% VWC); colour = feature value. Refit as in Figure 7. Source: `reports/paper/figures/figS1_et_shap_summary.png`."),
  ...figure(PF + "figS2_et_feature_importance.png", 4.6, 9, "Impurity-based (MDI) feature importance per sector (share of the total impurity decrease, unitless), from the same refits as Figure 7. Source: `reports/paper/figures/figS2_et_feature_importance.png`."),
  P(`The impurity importance (Figure 9) agrees with the SHAP ranking. Averaged over sectors, its largest values are ${Object.entries(EV.mdi_mean_top).slice(0, 5).map(([k, v]) => `\`${k}\` ${f3(v)}`).join(", ")} (\`reports/tables/p9_et_mdi.csv\`). It also exposes sector-specific behaviour: \`quarter\` alone accounts for 0.41 of the impurity decrease in Sector 2, and \`doy_cos\` for 0.31 in Sector 3, while Sectors 4 and 5 rely mostly on the moisture-history features.`),

  // ------------------------------------------------------------- 8
  H1("8 Discussion"),
  H2("8.1 Behaviour of the model"),
  P("The results describe a model that mainly locates each row within the season and within the recent moisture trajectory. That is what the target rewards: a mean over the next 144 rows is largely fixed by the current level, the recent maximum and mean, and the time of year. The deep, small-leaf trees chosen by the tuning (Table 6) fit this structure closely, and averaging over 100–500 randomised trees keeps the variance low. The seed-to-seed standard deviation of MAE is at most 0.165 % VWC in every sector (Table 8)."),
  H2("8.2 Where and why the model fails"),
  P("Accuracy depends most on the amount of data. Sectors with 9,531–12,676 rows reach MAE 0.515–1.369 % VWC. Sector 3, with 1,118 rows and a median window span of 335.7 h, has MAE 2.764 % VWC and R² 0.867. Its window mixes conditions from several weeks, so the current inputs describe it poorly. The largest individual errors arise where the target window crosses a gap in the file or the end of the season (Section 7.2). This is a property of the row-counted target rather than of the soil: no input at row *i* can announce that the next 144 rows of the file lie in a much drier period. Rare classes are predicted less reliably than frequent ones, which lowers F1-macro below accuracy in three sectors. In Sector 3 the model also shrinks predictions away from the Saturation class."),
  H2("8.3 The role of calendar features"),
  P("Calendar features rank first in the SHAP analysis. Within one season and one site, day-of-year is a strong proxy for crop stage, weather regime and irrigation phase, so its importance is plausible. It has two implications. First, the model is unlikely to transfer unchanged to another year or site, where the same date corresponds to different conditions. Second, under a cross-validation that assigns random 3-day blocks to folds, calendar features let the model place a test row between training rows from neighbouring dates. That is interpolation within the season rather than forecasting of an unseen period, and it is one way the evaluation can be optimistic (Section 9)."),
  H2("8.4 The water response"),
  P("The planned irrigation volume ranks eighth globally, so the model uses the irrigation plan. Its response, however, is not monotone. In Sectors 3 and 4 the median predicted gain from extra water is close to zero, and about half of the rows show a negative gain. One explanation is confounding in the historical data: irrigation was triggered by falling moisture, so large planned volumes coincide with drying conditions. A flexible model can learn that association rather than the causal effect of water. As fitted, the model describes the moisture that accompanied a given plan in the historical data. It should not be used to choose irrigation volumes in Sectors 3 and 4 without a monotone constraint or a separate response model."),
  H2("8.5 Practical implications"),
  P("For a decision-support system such as FarmGuard-IS, the results indicate that (i) per-sector models are needed, because the sectors differ in moisture regime, class mix and dominant features; (ii) a short history of past moisture readings carries most of the predictive information, which a field node can supply; and (iii) before a model is used to allocate water, its water response must be checked for physical consistency and, where necessary, constrained."),

  // ------------------------------------------------------------- 9
  H1("9 Limitations and Future Work"),
  H2("9.1 Limitations"),
  ...numbered("n3", [
    "**The planned water volume is an input.** `water_vol_to_24h` covers the same rows as the target. The model predicts the window mean given the water that will be applied; it does not forecast moisture without an irrigation plan. Its learned water effect is confounded by the historical controller, and it is not monotone (Section 7.4).",
    "**Cross-validation estimates only.** No independent test period was set aside for this target. All results are cross-validation estimates on the same data on which the configuration was selected (Section 5.5).",
    "**Adjacent blocks share information.** Each target averages the next 144 rows, so rows near the end of a 3-day block have target windows that reach into the next block, which is often in a training fold. Training and test rows can therefore share target readings. The reported accuracy is optimistic, by an amount not measured here.",
    "**The target is a row-window mean, not a fixed-horizon forecast.** In Sector 3 the window spans a median of 335.7 h. On a fixed 24-h clock-time target with a chronological split (not reported here), our models did not outperform persistence.",
    "**Data limitations.** One site and one season; weather and soil temperature from reanalysis rather than on-site sensors; EC and pH columns with unfiltered sensor error codes; a small Sector 3. Nothing is shown about other farms, other years, or open-field conditions in Egypt.",
  ]),
  H2("9.2 Future work"),
  ...numbered("n4", [
    "A purged cross-validation that removes training rows whose information window overlaps a test block, to measure the optimism of limitation 3.",
    "A monotone constraint on the planned water volume, or a separate physically based response term, so that the water response becomes usable for irrigation decisions.",
    "A chronological evaluation on new data, such as the AquaGuard field nodes, with a fixed clock-time horizon.",
    "An ablation of the calendar features, to quantify how much of the accuracy depends on seasonal position within one year.",
  ]),
  P("Items 1–4 are proposals; none has been carried out for the results reported here."),

  // ------------------------------------------------------------- 10
  H1("10 Conclusion"),
  P(`This study set out to model the published moving-window soil-moisture target of a public five-sector irrigation dataset with information available at prediction time plus the irrigation plan. We implemented ET-level-F1, one Extremely Randomized Trees regressor per sector, using 15 published inputs and 21 past-only features. It was tuned by nested cross-validation and evaluated by grouped 5-fold cross-validation over 3-day blocks with five seeds. The model reaches a mean MAE of ${ov("MAE")} % VWC and a mean R² of ${ov("R2")} over the five sectors, with per-sector MAE from ${f3(C(2, "MAE").et_mean)} to ${f3(C(3, "MAE").et_mean)} % VWC. Its predictions rest mainly on seasonal position and the last 6–24 h of moisture. Its response to added irrigation is positive on the median in three sectors and close to zero, often negative, in two. These numbers are optimistic cross-validation estimates for a row-window target, not test results for a fixed-horizon forecast. The work provides a reproducible, documented baseline and identifies the steps needed before such a model can drive irrigation decisions: a purged evaluation, a monotone water response and a chronological test on new field data.`),

  // ------------------------------------------------------------- refs
  H1("References"),
  ...[
    "[1] T. Adamo, L. Colizzi, G. Dimauro, E. Guerriero, and N. Lomonte, “Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions,” *Smart Agricultural Technology*, vol. 15, Art. no. 102558, 2026, doi: 10.1016/j.atech.2026.102558.",
    "[2] T. Adamo, L. Colizzi, G. Dimauro, E. Guerriero, and N. Lomonte, “Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation,” Mendeley Data, V2, 2026, doi: 10.17632/c837v6p8ph.2. Licence CC BY 4.0.",
    "[3] H. Hersbach *et al.*, “The ERA5 global reanalysis,” *Quarterly Journal of the Royal Meteorological Society*, vol. 146, no. 730, pp. 1999–2049, 2020, doi: 10.1002/qj.3803.",
    "[4] Open-Meteo, “Historical Weather API.” [Online]. Available: https://open-meteo.com/en/docs/historical-weather-api (data licence CC BY 4.0).",
    "[5] P. Geurts, D. Ernst, and L. Wehenkel, “Extremely randomized trees,” *Machine Learning*, vol. 63, no. 1, pp. 3–42, 2006, doi: 10.1007/s10994-006-6226-1.",
    "[6] F. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.",
    "[7] S. M. Lundberg *et al.*, “From local explanations to global understanding with explainable AI for trees,” *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56–67, 2020, doi: 10.1038/s42256-019-0138-9.",
    "[8] D. R. Roberts *et al.*, “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,” *Ecography*, vol. 40, no. 8, pp. 913–929, 2017, doi: 10.1111/ecog.02881.",
    "[9] L. Breiman, “Random forests,” *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.",
    "[10] J. Bergstra, R. Bardenet, Y. Bengio, and B. Kégl, “Algorithms for hyper-parameter optimization,” in *Advances in Neural Information Processing Systems 24*, 2011, pp. 2546–2554.",
    "[11] T. Akiba, S. Sano, T. Yanase, T. Ohta, and M. Koyama, “Optuna: A next-generation hyperparameter optimization framework,” in *Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining*, 2019, pp. 2623–2631, doi: 10.1145/3292500.3330701.",
    "[12] S. M. Lundberg and S.-I. Lee, “A unified approach to interpreting model predictions,” in *Advances in Neural Information Processing Systems 30*, 2017, pp. 4765–4774.",
  ].map((t) => P(t, { align: AlignmentType.LEFT, indent: { left: 500, hanging: 500 } })),
  P("**Use of the dataset (CC BY 4.0).** The published preprocessed files were used unchanged; the 21 derived features are computed from them and stored separately. No original file was modified.", { before: 200 }),

  H1("Appendix A. Reproducibility and Evidence"),
  P("No model was trained or tuned for this manuscript. Every table number was read from the recorded results at git tag `v1.1-trackR` or from the committed P-09 tables; the builder scripts are in `reports/academic_docs/build/`."),
  table({ widths: [3200, 5826], head: ["Content", "Source"], rows: [
    ["Nested-CV runs (Tables 6, 8–10)", "`python -m src.models.phase4 --config configs/phase4.yaml --stage final` → `data/interim/phase4/L0/tasks.jsonl`"],
    ["Tables, figures and refits (Tables 11–13, Figures 1, 3–9)", "`python -m src.evaluation.p09_reports --config configs/p09_reports.yaml --stage all` → `reports/tables/p9_*`, `reports/paper/figures/`"],
    ["Dataset statistics (Tables 1, 3)", "`reports/tables/p5_dataset.csv`, `reports/tables/00_preprocessed_column_ranges.csv`"],
    ["Model configuration (Table 5)", "`src/models/zoo.py`, `src/models/phase4.py`, `configs/phase4.yaml`, `requirements.txt`"],
    ["Feature definitions (Table 4)", "`src/features/engineered.py`; tests in `tests/`"],
    ["Selection of the configuration", "`reports/tables/phase4_final_rank.csv`; `reports/DECISIONS.md` D-41, P-09"],
    ["Architecture diagram (Figure 2); evidence CSVs", "`reports/academic_docs/build/collect_evidence.py` (reads recorded results only)"],
  ], align: ["l", "l"] }),
  caption("Table", 14, "Where each result comes from."),
];

const doc = makeDoc("Per-sector Extra Trees for a moving-window soil-moisture target (ET-level-F1)", body);
save(doc, path.join(L.ROOT, "reports", "academic_docs", "02_Research_Manuscript_Our_Best_Method.docx"));
