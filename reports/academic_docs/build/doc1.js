// Document 1: Original published results (Adamo et al., 2026) vs our best final findings (ET-level-F1).
// Only two sources of results: the paper and ET-level-F1 (P-09, tag v1.1-trackR). No reproduction or
// intermediate results. Every table number is read from evidence.json (see export_json.py).
"use strict";
const path = require("path");
const L = require("./lib");
const { EV, P, H1, H2, H3, bullets, table, caption, figure, figureStack, figurePair, titlePage, tocPage, makeDoc, save,
  f3, f2, f1, sgn, AlignmentType } = L;

const MET = { F1_macro: "F1-macro", Accuracy: "Accuracy", MAE: "MAE (% VWC)", R2: "R²", RMSE: "RMSE (% VWC)" };
const HIGHER = { F1_macro: true, Accuracy: true, MAE: false, R2: true, RMSE: false };
const C = (s, m) => EV.cmp.find((r) => r.sector === s && r.metric === m);
const S = [1, 2, 3, 4, 5];
const F = "reports/academic_docs/figures/";
const PF = "reports/paper/figures/";

// --------------------------------------------------------------- metric tables (Tables 3–6)
function metricTable(m, tn) {
  const rows = S.map((s) => {
    const r = C(s, m);
    let outcome = r.et_better ? "Ours better" : "Published better";
    if (r.equal_at_2dp) outcome += " (equal at 2 d.p.)";
    return [`S${s}`, f2(r.published), `${f3(r.et_mean)} ± ${f3(r.et_sd)}`, `${f3(r.et_seed_min)} – ${f3(r.et_seed_max)}`,
      sgn(r.abs_diff), `${sgn(r.rel_diff_pct, 1)} %`, outcome];
  });
  return [table({
    widths: [700, 1150, 1500, 1500, 1150, 1100, 1926],
    head: ["Sector", "Published\n(Table 3, p. 11)", "Ours: ET-level-F1\nmean ± SD (5 seeds)", "Ours: range over\n5 seed-level means", "Absolute\ndifference", "Relative\ndifference", "Outcome"],
    rows, align: ["l", "r", "r", "r", "r", "r", "l"],
  }), caption("Table", tn, `${MET[m]} per sector (${HIGHER[m] ? "higher" : "lower"} is better). Published values are the two-decimal values of Adamo et al. [1], Table 3, p. 11. Ours = ET-level-F1 under the paper's 3-day grouped CV, mean ± standard deviation of the five seed-level CV means (seeds 42–46). Absolute difference = ours (rounded to 3 d.p.) − published; relative difference = absolute difference / published × 100.`)];
}

function counts() {
  const t3 = EV.cmp.filter((r) => r.metric !== "RMSE");
  const by = (m) => t3.filter((r) => r.metric === m && r.et_better).length;
  const bySec = (s) => t3.filter((r) => r.sector === s && r.et_better).length;
  return { total: t3.length, better: t3.filter((r) => r.et_better).length, eq2: t3.filter((r) => r.equal_at_2dp).length,
    within: t3.filter((r) => r.published_within_seed_range).length, by, bySec };
}
const K = counts();

// --------------------------------------------------------------- class shares (paper Fig. 5 labels vs ours)
// Paper Fig. 5 (p. 10): values printed on the pie labels. The smallest slices (<= 0.3 %) are assigned to classes
// by the pie's slice order (Danger, Stress, Optimal, Excess, Saturation); "–" = no slice printed.
const PAPER_FIG5 = {
  1: { Danger: 11.0, Stress: 54.8, Optimal: 26.5, Excess: 7.7, Saturation: null },
  2: { Danger: 56.1, Stress: 21.4, Optimal: 20.7, Excess: 1.7, Saturation: null },
  3: { Danger: 0.2, Stress: 16.8, Optimal: 34.0, Excess: 16.8, Saturation: 32.2 },
  4: { Danger: null, Stress: 49.6, Optimal: 40.5, Excess: 5.0, Saturation: 4.9 },
  5: { Danger: 24.0, Stress: 36.8, Optimal: 38.6, Excess: 0.3, Saturation: 0.3 },
};
const CLS = ["Danger", "Stress", "Optimal", "Excess", "Saturation"];
const share = (s, series, c) => EV.class_shares.find((r) => r.sector === s && r.series === series && r.class === c).share_pct;
function classTable(tn) {
  const rows = [];
  let maxGap = { v: 0 };
  S.forEach((s) => {
    rows.push([`S${s}`, "Published Fig. 5 (target, paper's training data)", ...CLS.map((c) => PAPER_FIG5[s][c] == null ? "–" : f1(PAPER_FIG5[s][c]))]);
    rows.push(["", "Our target (published files, all rows)", ...CLS.map((c) => f1(share(s, "target", c)))]);
    rows.push(["", "Ours: ET-level-F1 out-of-fold predictions", ...CLS.map((c) => f1(share(s, "ET-level-F1 (out-of-fold)", c)))]);
    CLS.forEach((c) => { const g = Math.abs((PAPER_FIG5[s][c] || 0) - share(s, "target", c)); if (g > maxGap.v) maxGap = { v: g, s, c }; });
  });
  return { maxGap, parts: [table({ widths: [800, 3126, 1020, 1020, 1020, 1020, 1020], head: ["Sector", "Series", ...CLS], rows, align: ["l", "l", "r", "r", "r", "r", "r"] }),
    caption("Table", tn, "Agronomic-class shares (%) per sector. Row 1: values printed on the pie labels of Adamo et al. [1], Fig. 5, p. 10 (slices of 0.3 % or less are assigned to a class by the pie's slice order; “–” = no slice printed). Row 2: the class of the published target over all rows of our copy of the dataset. Row 3: classes of ET-level-F1's out-of-fold predictions, pooled over 5 seeds (recorded predictions, no refit). Classes use the Table 2 thresholds of [1] with left-closed intervals.")] };
}

// --------------------------------------------------------------- sensitivity summary
const sens = (s, m) => EV.sens.find((r) => r.sector === s && r.minutes === m);
function sensTable(tn) {
  const rows = S.map((s) => [`S${s}`, sgn(sens(s, 10).median), `${f1(sens(s, 10).share_negative_pct)} %`, sgn(sens(s, 60).median), `${f1(sens(s, 60).share_negative_pct)} %`, sgn(sens(s, 180).median), `${f1(sens(s, 180).share_negative_pct)} %`]);
  return [table({ widths: [800, 1371, 1371, 1371, 1371, 1371, 1371], head: ["Sector", "+10 min\nmedian Δ", "+10 min\nrows < 0", "+60 min\nmedian Δ", "+60 min\nrows < 0", "+180 min\nmedian Δ", "+180 min\nrows < 0"], rows, align: ["l", "r", "r", "r", "r", "r", "r"] }),
    caption("Table", tn, "ET-level-F1: predicted change of the target, Δ_{VWC} = f(x, w + Δw) − f(x, w) in % VWC, for added irrigation of +10, +60 and +180 min at 1.1 L/min, and the share of rows with a negative predicted change. Out-of-fold refits of the seed-42 fold models with their recorded hyperparameters; the refits reproduce the recorded fold predictions exactly (maximum absolute difference 0). Source: reports/tables/p9_sensitivity_boxstats.csv. The paper prints no numeric values for its Fig. 6.")];
}

// --------------------------------------------------------------- SHAP ranking
const PAPER_FIG7 = ["ec", "soil_temperature_7-18cm", "soil_moisture", "water_vol_to_24h", "quarter", "weather_temp", "weather_pressure", "ph", "weather_wind_speed", "water_vol_past_4h"];
function shapTable(tn) {
  const et = EV.shap_global.slice().sort((a, b) => b.mean_abs_shap_unweighted_over_sectors - a.mean_abs_shap_unweighted_over_sectors);
  const rows = PAPER_FIG7.map((f, i) => [String(i + 1), `\`${f}\``, `\`${et[i].feature}\``, f3(et[i].mean_abs_shap_unweighted_over_sectors)]);
  return { et, parts: [table({ widths: [800, 3000, 3000, 2226], head: ["Rank", "Published Fig. 7 (order of bars; no values printed)", "Ours: ET-level-F1", "Ours: mean |SHAP| (% VWC)"], rows, align: ["c", "l", "l", "r"] }),
    caption("Table", tn, "Global feature ranking by mean absolute SHAP value, top 10. Left: the bar order of Adamo et al. [1], Fig. 7, p. 12 (15 features; no numeric values printed, so none are read off the chart). Right: ET-level-F1 (36 features), unweighted mean over the five sectors of each sector's mean |SHAP|; one refit per sector on all rows with the recorded hyperparameters of seed 42, outer fold 0; path-dependent TreeSHAP on 500 random rows per sector. Source: reports/tables/p9_shap_global.csv.")] };
}

// =============================================================== content
const ds = (s) => EV.dataset.find((r) => r.sector === `S${s}`);
const CROP = { 1: "Tomato; sandy clay loam", 2: "Tomato; sandy clay loam", 3: "Tomato; soilless pot", 4: "Zucchini; sandy clay loam", 5: "Blueberry; sandy clay loam" };
const ratio = (s) => C(s, "RMSE").et_mean / C(s, "MAE").et_mean;
const shap = shapTable(11);
const cls = classTable(9);
const etRank = (f) => shap.et.findIndex((r) => r.feature === f) + 1;
const etVal = (f) => f3(shap.et.find((r) => r.feature === f).mean_abs_shap_unweighted_over_sectors);

const body = [
  ...titlePage("Original Published Results versus Our Best Final Findings",
    "Adamo et al. (2026), per-sector soil-moisture models for multi-sector irrigation, compared with our per-sector Extra Trees model (ET-level-F1)",
    ["FarmGuard-IS machine-learning component, AquaGuard Egypt graduation project",
      "Computer & Communications Engineering, final-year project",
      "Prepared for supervisor review, 10 December 2026",
      "",
      "*Scope: the prediction-model results reported by the original paper (Table 3, Figs. 4–7) and the project's documented best final findings only. No model was trained, tuned or evaluated for this document.*"]),
  ...tocPage("1-2"),

  // ------------------------------------------------------------- 1
  H1("1 Introduction", { newPage: true }),
  H2("1.1 The original study"),
  P("Adamo, Colizzi, Dimauro, Guerriero and Lomonte [1] address irrigation scheduling for several crop sectors that share a restricted water supply. Their framework, *empirical decision model learning* (EDML), has two layers. First, for every sector *s* a regression model f_{s} is learned from field data; it maps the observed state of the sector and a candidate water volume w_{s} to a scalar soil-moisture response y_{s} = f_{s}(x_{s}, w_{s}) ([1], p. 5, Eq. 7). Second, the trained models are embedded as linear and binary constraints in a mixed-integer linear program (MILP) that allocates the available water across sectors ([1], p. 6 and Appendix A)."),
  P("The response variable is the *Mean Trend Target*: the mean volumetric water content (VWC, %) over the coming irrigation period of 24 h ([1], p. 8, Sec. 4.3.2). Because the model must be embeddable in a MILP, the authors restricted the candidate learners to tree-based regressors (decision tree, random forest, gradient boosting and XGBoost) and retained the one with the highest R² in a 3-day stratified group cross-validation (CV) ([1], p. 10, Sec. 4.4.1). XGBoost, trained with a monotone constraint on the water input, was selected in all five sectors ([1], p. 10; Table 3, p. 11). Table 3 of the paper reports four prediction metrics per sector: macro-averaged F1 score, accuracy, mean absolute error (MAE) and the coefficient of determination R²."),
  P("The paper also reports decision-level results of the MILP, such as the share of sector-instances kept in the optimal moisture range and the water saved against three rule-based baselines ([1], pp. 12–15). These results require the optimisation model, which our project did not build. They are therefore outside the scope of this comparison."),
  H2("1.2 Objective of our research"),
  P("Our work is the machine-learning component of FarmGuard-IS, the smart-irrigation part of the AquaGuard Egypt graduation project. Its brief was to reproduce the prediction model of [1] on the paper's own public dataset [2] and then to look for a more accurate model under a fair comparison. After several documented phases, the project fixed its final like-for-like setting: the published preprocessed files, the published target and the paper's own 3-day grouped CV (reviewer decision P-09, recorded in `reports/DECISIONS.md`). Under that setting, the best final model is **ET-level-F1**: one Extra Trees regressor per sector [5], predicting the target level directly, with the paper's 15 inputs plus 21 features computed from past values only."),
  H2("1.3 Purpose and scope of this comparison"),
  P("This document answers one question: how do our best final findings compare with the prediction results that the original paper publishes? It uses exactly two sources of results:"),
  ...bullets([
    "**Published results:** Table 3 (p. 11) and the prediction-model figures (Figs. 4–7, pp. 9–12) of [1].",
    "**Our best final findings:** the recorded Phase 4 results of ET-level-F1 under the paper's protocol (5 sectors × 5 seeds × 5 outer folds, git tag `v1.1-trackR`), and the P-09 figures derived from them.",
  ]),
  P("ET-level-F1 is identified as the best final model by three project records: (i) reviewer decision P-09, which names it as the model of the final documents; (ii) the final ranking `reports/tables/phase4_final_rank.csv`, where it ranks first of the five finalists on mean sector MAE; and (iii) the Checkpoint 6 section of `reports/REVIEW_PACKET.md`. Earlier reproduction attempts, intermediate configurations and weaker models are deliberately left out of every table and figure that follows."),

  // ------------------------------------------------------------- 2
  H1("2 Experimental Context"),
  P("This section summarises only the settings needed to read the comparison. Differences between the two setups are noted where they change how the numbers should be interpreted."),
  H2("2.1 Dataset"),
  P("Both studies use the public dataset of [2] (Mendeley Data, DOI 10.17632/c837v6p8ph, licence CC BY 4.0), collected from February to September 2025 on a farm in Arnesano (Lecce, Italy). It covers five irrigation sectors at 10-min resolution: soil moisture, electrical conductivity (EC) and pH from in-field probes; irrigation-valve logs; and weather and soil-temperature series from the Open-Meteo historical API, which is based on ERA5 reanalysis [3]. Our copy is byte-identical to both public versions of the record (31 of 31 files, SHA-256 verified). Version 1 was the only version online when [1] appeared, and the paper's data-availability statement (p. 16) cites the record without a version number."),
  P("We used the published preprocessed file of each sector unchanged. Table 1 lists the sectors."),
  table({ widths: [700, 2200, 900, 1700, 1700, 1826], head: ["Sector", "Crop; soil ([1], Table 1)", "Rows", "First row", "Last row", "Rows where row i+144 is exactly 24 h later"],
    rows: S.map((s) => [`S${s}`, CROP[s], ds(s).rows.toLocaleString("en-US"), ds(s)["first row"].slice(0, 16), ds(s)["last row"].slice(0, 16), `${f1(ds(s)["% rows where row i+144 is exactly 24 h later"])} %`]),
    align: ["l", "l", "r", "l", "l", "r"] }),
  caption("Table", 1, "The five sectors of the published preprocessed files. Rows and dates: `reports/tables/p5_dataset.csv`; crop and soil: [1], Table 1, p. 7 (as summarised in `reports/DATA_AUDIT.md`). The last column shows how often the target window of 144 rows spans exactly 24 h of clock time (see Section 2.2)."),
  P("Three observations indicate that the data used to produce Table 3 of [1] were not exactly these files (`reports/DATA_AUDIT.md` §5): Fig. 4 of [1] (p. 9) shows Sector 3 data until late July, whereas the published Sector 3 file ends on 25 June 2025; the agronomic-class mix of the published target differs from Fig. 5 of [1] by up to 21.7 percentage points (Section 4.3); and the authors' published code does not regenerate the published preprocessed files. These facts are relevant to every comparison below."),
  H2("2.2 Target variable"),
  P("Both studies predict the published column `target_mean_24h`. In the published files, the value at row *i* is the mean soil moisture (% VWC) over rows *i* to *i* + 143 of the file, row *i* included. The paper describes this target as the rolling average over the next 24 h ([1], p. 8). Because cleaning left gaps in the files, the 144-row window equals 24 h of clock time only where the rows are gap-free: in 48.3 %, 60.1 %, 0 %, 30.1 % and 19.1 % of the rows of Sectors 1 to 5 (Table 1). We therefore refer to it as the 144-row window target. Both studies use the same column, so this property affects the two sets of results in the same way."),
  H2("2.3 Inputs"),
  P("The paper's model uses 15 inputs, identified from the bars of its global SHAP plot ([1], Fig. 7, p. 12): soil moisture, EC and pH; six ERA5 weather variables; two ERA5 soil temperatures; two calendar fields (`quarter`, `day_period`); the water applied in the previous 4 h (`water_vol_past_4h`); and the water planned over the target window (`water_vol_to_24h`), which is the decision variable of the MILP. ET-level-F1 uses the same 15 inputs (feature set F0) plus 21 features computed from past values only (feature set F1): soil-moisture lags (1, 3, 6, 24 h), differences, rolling mean, minimum and maximum, a 6-h trend, hours since the last irrigation, water applied in the past 24 h, sine and cosine encodings of the time of day and the day of the year, and 24-h means of lagged weather. Unit tests check that changing future values leaves every F1 feature unchanged."),
  H2("2.4 Preprocessing"),
  P("The preprocessed files already contain the dataset authors' cleaning: 10-min resampling, interpolation of sparse sensor readings, range clipping, spike removal and flat-line truncation ([1], p. 8, Sec. 4.2). We added no cleaning and dropped no rows. Missing input values are passed to the trees, which handle them natively; no scaling is applied. Continuous predictions and targets are mapped to five agronomic classes (Danger, Stress, Optimal, Excess, Saturation) with each sector's thresholds from [1], Table 2 (p. 8), to compute F1-macro and accuracy."),
  H2("2.5 Evaluation methodology and selected method"),
  P("Table 2 sets the two protocols side by side. The paper does not state the number of folds, the stratification label, the block-to-fold assignment, the random seed, the hyperparameters or how CV scores were aggregated (`reports/PAPER_SPEC.md` §3, §5). Our protocol fixes each of these explicitly, following the most faithful reading of the paper (`reports/ASSUMPTIONS.md`, A-06 to A-08)."),
  table({ widths: [2000, 3500, 3526], head: ["Item", "Original paper [1]", "Our best final setting (ET-level-F1)"], rows: [
    ["Algorithm", "XGBoost, one model per sector, monotone constraint on the water input (p. 10)", "Extra Trees (scikit-learn 1.9.1), one model per sector, no monotone constraint"],
    ["Inputs", "15 (Fig. 7, p. 12)", "36 = the same 15 + 21 past-only features"],
    ["Target", "`target_mean_24h` (Mean Trend Target, p. 8)", "Same published column, predicted as a level"],
    ["Hyperparameters", "Not stated in the paper", "Tuned per outer fold: Optuna TPE, 30 trials, inner 3-fold grouped CV minimising MAE"],
    ["Outer CV", "3-day stratified group CV (p. 10); folds, seed and aggregation not stated", "StratifiedGroupKFold, 5 folds over 3-day blocks, stratified on the target's agronomic class, shuffled; repeated with seeds 42–46"],
    ["Reported value", "One value per sector and metric, two decimals", "Mean ± SD over 5 seed-level means (each the mean of 5 fold scores)"],
    ["Metrics", "F1-macro, accuracy, MAE, R² (Table 3)", "The same four, plus RMSE, maximum absolute error and bias"],
    ["Model selection", "Highest R² among DT, RF, GB, XGBoost (p. 10)", "Lowest mean MAE among 66 screened configurations, then 5 finalists with 5 seeds (`phase4_final_rank.csv`)"],
  ], align: ["l", "l", "l"] }),
  caption("Table", 2, "Experimental settings that affect the interpretation of the comparison. Paper items are quoted with page numbers from [1]; our items come from `configs/phase4.yaml`, `src/models/phase4.py` and `src/models/zoo.py`."),
  P("Two consequences follow directly. First, the comparison with Table 3 is **indicative**: our values are averages over five seeds of our own fold assignment, while the paper's value comes from an unstated fold assignment and aggregation. Second, the grouped CV assigns random 3-day blocks to folds, while each target averages the next 144 rows. Rows near the end of a block therefore have target windows that reach into the neighbouring block, which is often in a training fold. This makes every number under this protocol, the paper's and ours, optimistic about prediction on unseen periods [8]. The size of this effect was not measured for the final results."),

  // ------------------------------------------------------------- 3
  H1("3 Comparison of Published Results and Our Best Findings"),
  H2("3.1 How to read the tables"),
  ...bullets([
    "**Direction:** for F1-macro, accuracy and R², higher is better; for MAE and RMSE (both in % VWC), lower is better. The paper does not state the unit of MAE; it is taken to be % VWC, the unit of the target (`reports/PAPER_SPEC.md`, Q13).",
    "**Differences** are ours minus published. Relative differences divide by the published value. A cell is “equal at 2 d.p.” when our mean, rounded to the paper's two decimals, equals the printed value.",
    "**Seed range:** the lowest and highest of our five seed-level means. It shows whether a published value falls within the variability of our own protocol.",
    "**Comparability:** all values are cross-validation estimates under the same type of grouped CV, but not under identical folds or aggregation (Section 2.5). Differences of a few thousandths should not be over-interpreted.",
  ]),
  H2("3.2 Per-metric comparison"),
  H3("3.2.1 F1-macro"),
  ...metricTable("F1_macro", 3),
  P(`F1-macro is the only Table 3 metric on which our model is mostly below the published values: it is higher in ${K.by("F1_macro")} of 5 sectors (Sector 3: 0.725 vs 0.66, +9.8 %). In Sectors 1 and 5 the shortfall is small (−1.1 % and −0.6 %). In Sectors 2 and 4 it is substantial (−8.0 % and −11.3 %). F1-macro averages the per-class F1 scores, so a rare class that is predicted poorly lowers it strongly even when overall accuracy is high. The paper reports F1-macro above accuracy in Sectors 1, 2 and 5 (for example 0.97 vs 0.95 in Sector 1). This is unusual under the strong class imbalance of Fig. 5 and may mean that the paper computed F1-macro differently: for example over the classes present in each fold, or on a different class granularity (\`reports/PAPER_SPEC.md\` §9). Our F1-macro averages over the classes present in the target or the prediction of each fold. Because the paper's definition is not stated, part of this gap may be definitional rather than a difference in model quality.`),
  H3("3.2.2 Accuracy"),
  ...metricTable("Accuracy", 4),
  P(`Our accuracy is higher than the published value in ${K.by("Accuracy")} of 5 sectors, by +1.2 % (S1) to +9.2 % (S3). The exception is Sector 2 (0.953 vs 0.96, −0.7 %). All differences are within ±0.07 in absolute terms, so on this metric the two sets of results are close. Accuracy is dominated by the frequent classes, which explains why it can rise while F1-macro falls (Sectors 2 and 4).`),
  H3("3.2.3 Mean absolute error"),
  ...metricTable("MAE", 5),
  P(`MAE is the metric with the most consistent difference: our MAE is lower than the published value in all ${K.by("MAE")} sectors. The reduction ranges from 0.085 % VWC in Sector 2 (−14.2 %) to 0.926 % VWC in Sector 3 (−25.1 %). Relative to the published values it is largest in Sector 1 (−53.2 %). For every sector the published value lies outside our five-seed range. The ordering of sectors by MAE is the same in both studies: S2 < S1 < S4 < S5 < S3 (published 0.60, 1.71, 2.07, 2.08, 3.69; ours 0.515, 0.800, 1.318, 1.369, 2.764). The two studies therefore agree on which sectors are easy and which are hard, and differ in the size of the error.`),
  H3("3.2.4 Coefficient of determination"),
  ...metricTable("R2", 6),
  P(`Our R² is higher than the published value in ${K.by("R2")} of 5 sectors. The largest difference is in Sector 3 (0.867 vs 0.65, +33.4 %), followed by Sector 1 (0.979 vs 0.89, +10.0 %). In Sector 5 our mean (0.984) is equal to the published 0.98 at two decimals, and the published value lies within our five-seed range; this is the only one of the ${K.total} cells for which that is true. In Sector 2 our R² is slightly lower (0.984 vs 0.99, −0.6 %). Sector 3 has the lowest R² in both studies.`),
  H3("3.2.5 Root-mean-square error (not reported in the paper)"),
  table({ widths: [1500, 2500, 2500, 2526], head: ["Sector", "Published", "Ours: mean ± SD (5 seeds)", "Ours: seed range"],
    rows: S.map((s) => { const r = C(s, "RMSE"); return [`S${s}`, "not stated in the paper", `${f3(r.et_mean)} ± ${f3(r.et_sd)}`, `${f3(r.et_seed_min)} – ${f3(r.et_seed_max)}`]; }), align: ["l", "l", "r", "r"] }),
  caption("Table", 7, "RMSE (% VWC) of ET-level-F1 per sector. The paper does not report RMSE, so no difference can be computed; the values are given for completeness."),
  P(`RMSE is ${f1(Math.min(...S.map(ratio)))} to ${f1(Math.max(...S.map(ratio)))} times our MAE, depending on the sector (for example 1.316 vs 0.515 in Sector 2, a ratio of ${f1(ratio(2))}). A ratio well above 1 means that a minority of rows carry large errors; Section 4.6 locates them.`),
  H2("3.3 Summary of the comparison"),
  table({ widths: [6026, 1500, 1500], head: ["Comparison (Table 3 metrics only)", "Cells", "Count"], rows: [
    ["Our mean is better than the published value", String(K.total), String(K.better)],
    ["… of which equal at the paper's 2-decimal precision", String(K.total), String(K.eq2)],
    ["Published value lies within our five-seed range", String(K.total), String(K.within)],
    ...["F1_macro", "Accuracy", "MAE", "R2"].map((m) => [`Our mean is better: ${MET[m]}`, "5", String(K.by(m))]),
    ...S.map((s) => [`Our mean is better: Sector ${s} (of the four metrics)`, "4", String(K.bySec(s))]),
  ], align: ["l", "r", "r"] }),
  caption("Table", 8, "Counts computed from Tables 3–6 (also `reports/tables/p9_summary.csv`). A “cell” is one sector–metric pair of Table 3 of [1]."),
  P(`Our mean is better than the published value in ${K.better} of the ${K.total} Table 3 cells, and one of these (R² in Sector 5) is a tie at the paper's precision. By metric: MAE ${K.by("MAE")}/5, accuracy ${K.by("Accuracy")}/5, R² ${K.by("R2")}/5 and F1-macro ${K.by("F1_macro")}/5. Sector 3 is the only sector in which our model is better on all four metrics. Sector 2 is the sector in which it is better least often: only on MAE. The six cells in which the published value is better are F1-macro in Sectors 1, 2, 4 and 5, and accuracy and R² in Sector 2.`),

  // ------------------------------------------------------------- 4
  H1("4 Figures and Visual Comparison"),
  P("The paper's figures that concern the prediction model are Figs. 4–7 ([1], pp. 9–12; Table 3 is numeric). Figs. 1–3 are an illustration, a diagram and photographs, and Figs. 8–11 show MILP outcomes, so none of them has a counterpart here. Figures from [1] are reproduced unmodified under its CC BY-NC-ND 4.0 licence, with attribution. Our figures are the saved P-09 figures (`reports/paper/figures/`), except Figure 1, which is drawn from the recorded numbers of Tables 3–7 for this document. Figures labelled “refit” use models refitted with the recorded hyperparameters (DECISIONS D-51); the refits reproduce the recorded predictions exactly."),
  H2("4.1 Table 3 in graphical form"),
  ...figure(F + "D1_table3_published_vs_ET.png", 6.3, 1, "Published Table 3 values of Adamo et al. [1] (black diamonds) and ET-level-F1 (bars, mean ± SD over 5 seeds) per sector, for the four Table 3 metrics and RMSE (not reported by the paper). Source of our values: `reports/academic_docs/evidence/doc1_published_vs_et.csv`, read from the recorded Phase 4 L0 task records (tag `v1.1-trackR`). Drawn for this document from recorded numbers only."),
  P("**What it shows and what it demonstrates.** Figure 1 condenses Tables 3–7. In the MAE panel every diamond lies above its bar: the published error is larger in all five sectors. In the R² and accuracy panels the diamonds sit near or below the bar tops, except in Sector 2. In the F1-macro panel the diamonds of Sectors 2 and 4 lie clearly above the bars. **Relation to the paper and significance.** The figure makes the main pattern of Section 3 visible at a glance: our model's continuous error is lower, while its class-level F1-macro is not uniformly better. The error bars are short compared with most of the gaps, so the pattern does not depend on the choice of seed. They do not, however, include the unknown variability of the paper's own fold assignment."),
  H2("4.2 Soil-moisture data per sector (paper Fig. 4)"),
  ...figurePair({ file: F + "paper_fig4.png", width: 2.85, label: "(a) Adamo et al. [1], Fig. 4, p. 9 (reproduced unmodified, CC BY-NC-ND 4.0)" },
    { file: PF + "fig4_dataset_soil_moisture.png", width: 2.85, label: "(b) Ours: retained rows of the published preprocessed files" }, 2,
    "Soil moisture per sector. (a) The paper's figure shows retained samples (green) and samples discarded by its cleaning pipeline (red). (b) Our figure shows the rows of the published preprocessed files, which contain only retained samples; the y-axis is soil moisture in % VWC (0–100) and the x-axis the date in 2025. Source of (b): `reports/paper/figures/fig4_dataset_soil_moisture.png`."),
  P("**What it demonstrates.** Both panels show the same five moisture regimes: Sectors 1 and 2 at intermediate moisture during the irrigation season, followed by a long, slow dry-down; Sectors 3 and 4 wetter throughout; and Sector 5 high until early September, then falling towards zero. **Relation and significance.** This is a data figure, not a model result, but it is the clearest visual evidence that the data behind Table 3 and the published files are not identical. In (a), Sector 3 continues into late July. In (b), the published Sector 3 file ends on 25 June 2025 and has only 1,118 rows, against 9,531–12,676 in the other sectors. Any comparison of Sector 3 results must take this difference into account."),
  H2("4.3 Agronomic-class distribution (paper Fig. 5)"),
  ...figureStack([
    { file: F + "paper_fig5.png", width: 4.6, label: "(a) Adamo et al. [1], Fig. 5, p. 10 (reproduced unmodified, CC BY-NC-ND 4.0): class distribution of the Mean Trend Target in the paper's training data" },
    { file: PF + "fig5_class_distribution.png", width: 6.0, label: "(b) Ours: target (top row) and ET-level-F1 out-of-fold predictions (bottom row). Source: `reports/paper/figures/fig5_class_distribution.png`" }],
    3, "Agronomic-class shares per sector. (a) The paper's target in its training data. (b) Ours: the published target over all rows (top row) and ET-level-F1's out-of-fold predictions pooled over 5 seeds (bottom row; recorded predictions, no refit). Classes from the Table 2 thresholds of [1]. Numeric values in Table 9."),
  ...cls.parts,
  P(`**What it demonstrates.** The two figures answer different questions. The paper's Fig. 5 describes its training target. Our figure adds the class mix of the model's predictions. **Observation 1: the targets differ.** Our target shares differ from the paper's printed shares by up to ${f1(cls.maxGap.v)} percentage points (Sector ${cls.maxGap.s}, class ${cls.maxGap.c}: 34.0 % in [1] vs 55.7 % in the published files). The paper shows Excess classes in Sectors 1 and 2 (7.7 % and 1.7 %) that do not occur in the published target at all. Because the target is computed directly from the data, a different class mix means different data. This is the second piece of evidence, after Figure 2, that Table 3 was computed on data that differ from the published files. **Observation 2: our predictions reproduce our target's class mix closely.** In Sectors 1, 2, 4 and 5 the out-of-fold predicted shares are within 3.2 percentage points of the target shares in every class. In Sector 3 the model under-predicts the extreme class (Saturation 11.9 % vs 20.2 %) and over-predicts Excess and Optimal. **Significance.** The class-based metrics of Table 3 (F1-macro, accuracy) depend on the class mix. Since the two targets have different mixes, part of the F1-macro and accuracy differences in Section 3 may come from the data rather than from the models.`),
  H2("4.4 Sensitivity of the prediction to added irrigation (paper Fig. 6)"),
  ...figureStack([
    { file: F + "paper_fig6.png", width: 5.2, label: "(a) Adamo et al. [1], Fig. 6, p. 11 (reproduced unmodified, CC BY-NC-ND 4.0)" },
    { file: PF + "fig6_sensitivity.png", width: 6.3, label: "(b) Ours: ET-level-F1 (refit, out-of-fold, seed 42). Source: `reports/paper/figures/fig6_sensitivity.png`" }],
    4, "Predicted change of the target for added irrigation of +10, +30, +60, +120 and +180 min. (a) The paper's box plots, all sectors in one panel; y = predicted VWC gain (%). (b) Ours: ET-level-F1, one panel per sector; y = predicted Δ_{VWC} (% VWC); boxes = quartiles, whiskers = 1.5 IQR, diamonds = means, outliers not drawn. Refit: out-of-fold refits of the seed-42 fold models with recorded hyperparameters, at 1.1 L/min (the flow rate of the published water volumes). Note that the y-axis scales differ between sectors in (b)."),
  ...sensTable(10),
  P("**What the figures show.** Both figures apply the same scenarios: increase the planned water input `water_vol_to_24h` and measure how the predicted target changes. The paper states that in the mineral-soil sectors (1, 2, 4 and 5) more water monotonically increased the predicted gain, that Sector 4 was highly sensitive (a gain of about +10 %), that Sectors 1, 2 and 5 had a damped response and that Sector 3 had very high variance ([1], p. 11). No numeric box values are printed."),
  P("**Observations on our model.** In Sectors 1, 2 and 5 the median predicted gain of ET-level-F1 rises with the added water: from +0.434 to +3.679 % VWC in Sector 1, from +0.198 to +1.483 in Sector 2 and from +0.220 to +1.006 in Sector 5 (+10 to +180 min). This agrees qualitatively with the paper's description of a damped but positive response in these sectors. In Sectors 3 and 4 our median gain stays close to zero (Sector 3: −0.008 to +0.190; Sector 4: 0.000 to +0.029), and 38.2–53.8 % (S3) and 42.4–53.6 % (S4) of the rows show a negative predicted gain. In Sectors 1, 2 and 5 the share of negative gains is 13.4–27.0 %."),
  P("**Relation to the paper.** The main difference is structural. The paper's XGBoost models carry a monotone constraint on the water input ([1], p. 10); ET-level-F1 has none, so more water can lower its prediction. Our results do not reproduce the paper's statement of high sensitivity in Sector 4; our median gain there is close to zero. A visual reading of the paper's Fig. 6 (no values are printed) suggests that its Sector 4 median is also close to zero, with a long upper whisker. The same figure shows whiskers below zero in several sectors; the paper does not discuss them. Because only qualitative statements are available, no numerical comparison is possible. **Significance.** For irrigation decisions the sign of the water response matters more than its accuracy. As fitted, our model's water response is not physically consistent in Sectors 3 and 4. It should not be used to choose irrigation volumes there without a monotone constraint or a separate response model."),
  H2("4.5 Global feature importance (paper Fig. 7)"),
  ...figurePair({ file: F + "paper_fig7.png", width: 3.0, label: "(a) Adamo et al. [1], Fig. 7, p. 12 (reproduced unmodified, CC BY-NC-ND 4.0)" },
    { file: PF + "fig7_shap_global.png", width: 2.9, label: "(b) Ours: ET-level-F1 (refit). Source: `reports/paper/figures/fig7_shap_global.png`" }, 5,
    "Global SHAP feature importance, mean |SHAP value| per feature aggregated over sectors. (a) The paper's 15 features. (b) Ours: 36 features, unweighted mean over the five sectors of each sector's mean |SHAP| (% VWC); one refit per sector on all rows with recorded hyperparameters; path-dependent TreeSHAP [7] on 500 random rows per sector. The paper does not state how it aggregated over sectors."),
  ...shap.parts,
  P(`**What it demonstrates.** The two models rely on different information. In the paper, EC dominates, followed by soil temperature at 7–18 cm, current soil moisture and the planned water volume, which ranks fourth ([1], p. 12). In ET-level-F1, two groups lead: calendar position (\`doy_sin\` ${etVal("doy_sin")}, \`quarter\` ${etVal("quarter")}, \`doy_cos\` ${etVal("doy_cos")}) and recent moisture history (\`sm_max_24h\` ${etVal("sm_max_24h")}, \`sm_mean_6h\` ${etVal("sm_mean_6h")}, \`sm_mean_24h\` ${etVal("sm_mean_24h")}). EC drops to rank ${etRank("ec")} (${etVal("ec")}), and the planned water volume ranks ${etRank("water_vol_to_24h")} (${etVal("water_vol_to_24h")}). **Relation and significance.** The 21 past-data features take over most of the explanatory weight. This is consistent with the target's construction: a mean over the next 144 rows is largely fixed by the current season and the recent moisture level. It also points to a likely mechanism behind part of the CV optimism (Section 2.5). Under random 3-day blocks, calendar features let a model place a test row between training rows from neighbouring dates. This applies to any model under this protocol, but ET-level-F1 uses calendar features more heavily than the paper's model, whose only calendar inputs are \`quarter\` and \`day_period\`.`),
  H2("4.6 Prediction versus target (no counterpart in the paper)"),
  ...figure(PF + "figS3_et_pred_vs_target.png", 6.3, 6, "ET-level-F1: out-of-fold predictions against the target, seed 42, one panel per sector, with the line y = x; both axes in % VWC. Recorded predictions, no refit. Source: `reports/paper/figures/figS3_et_pred_vs_target.png`. The paper publishes no predicted-versus-observed plot."),
  P(`**What it demonstrates.** Most points lie close to the identity line, consistent with R² of 0.867–0.984. The largest errors form horizontal runs: in Sectors 1, 2 and 5 the prediction stays near the current moisture level (about 40–48 % VWC) while the target is far lower. These rows lie just before a gap in the file or the end of the irrigation season (Sector 1 in mid-April and on 13 July, Sector 2 on 26–29 June, Sector 5 on 1–2 September). There the 144-row window jumps across the gap into a much drier period, and the inputs at row *i* carry little sign of the drop. **Relation to the paper.** No such plot exists in [1], so it is not known whether the paper's model shows the same pattern. These runs of large errors are consistent with RMSE exceeding MAE by a factor of up to ${f1(Math.max(...S.map(ratio)))} (Table 7).`),

  // ------------------------------------------------------------- 5
  H1("5 Scientific Analysis of Differences"),
  P("Table 12 classifies the factors that could explain the differences in Sections 3 and 4 by the strength of the evidence behind them."),
  table({ widths: [1700, 1300, 3200, 2826], head: ["Factor", "Status", "Evidence", "Possible effect on the comparison"], rows: [
    ["Input features", "Confirmed", "ET-level-F1 uses 21 past-only features in addition to the paper's 15 (Section 2.3; unit-tested for no future values)", "Plausibly the main source of the lower MAE: these features rank highest in the SHAP analysis (Table 11)"],
    ["Algorithm and constraint", "Confirmed", "Extra Trees without monotone constraint vs XGBoost with monotone water constraint ([1], p. 10)", "A constraint restricts the function class; its absence allows the non-monotone water response of Table 10"],
    ["Hyperparameters", "Confirmed difference; paper's values unknown", "Ours tuned by nested CV (Section 2.5); paper: not stated", "Unknown direction"],
    ["Data", "Confirmed", "Sector 3 coverage differs (Fig. 2); class mix differs by up to 21.7 pp (Table 9); the authors' code does not regenerate the published files", "Changes the target distribution and therefore every metric, especially the class-based ones and Sector 3"],
    ["Fold assignment, seed, aggregation", "Unknown", "Not stated in [1]; ours: 5 folds × 5 seeds, mean of folds then mean over seeds", "Small to moderate; the published values lie outside our seed range in 19 of 20 cells, so the seed alone does not explain the gaps"],
    ["F1-macro definition and class granularity", "Unknown", "Paper's F1 > accuracy in 3 sectors (`PAPER_SPEC.md` §9); definition not stated", "May explain part of the F1-macro shortfall (Table 3)"],
    ["Model selection on the evaluation CV", "Confirmed for ours", "ET-level-F1 was chosen from 66 configurations screened on the same CV (seed 42); the paper chose its block size and learner on its CV ([1], p. 10)", "Both results are optimistic by a selection effect. A project check on seeds 43–46, which the screen did not see, found no sign that selecting on seed 42 inflated the finalists' margins"],
    ["CV leakage between neighbouring blocks", "Confirmed mechanism; size not measured", "144-row target windows reach into adjacent blocks (Section 2.5) [8]", "Inflates both studies' scores; may favour calendar-heavy models such as ours more"],
    ["Software versions and randomness", "Unknown for the paper", "Ours pinned (`requirements.txt`, Python 3.11.7); paper states none for the ML part", "Not expected to matter at two-decimal precision"],
    ["MAE unit", "Unknown", "Not stated in [1]; assumed % VWC", "If different, MAE would not be comparable"],
  ], align: ["l", "l", "l", "l"] }),
  caption("Table", 12, "Factors that may explain the differences between the published results and our best findings. “Confirmed” = documented in the paper or in the project records. “Unknown” = cannot be verified from the available information."),
  H2("5.1 Differences confirmed by evidence"),
  P("Four differences are documented: the input set (15 vs 36 inputs), the algorithm and its constraint, the tuning procedure, and the data (Sector 3 coverage, target class mix and the provenance of the published files). The first two are design choices of our model. The fourth is a property of the published dataset relative to the paper's description, so it would affect any re-analysis of the published files, not only ours."),
  H2("5.2 Explanations supported by technical reasoning"),
  P("The most consistent difference, lower MAE in every sector, coincides with the 21 past-moisture and calendar features, which dominate the SHAP ranking. Technically, a target that averages the next 144 rows is strongly autocorrelated with the recent moisture level, so features summarising the last 6–24 h are informative. This is a plausible explanation, not a demonstrated cause: we did not run an ablation that adds the features to the paper's exact model under the paper's exact folds. The F1-macro shortfall in Sectors 2 and 4 coincides with classes that are rare in our target (for example Stress at 14.2 % in Sector 2, and Excess and Saturation at 5.8 % and 0.1 % in Sector 4). A definitional difference in F1-macro is a competing explanation that cannot be separated from model quality with the information available."),
  H2("5.3 Factors that cannot be verified"),
  P("The paper does not state its folds, seed, hyperparameters, CV aggregation, F1 definition, class granularity, software versions or MAE unit, and the exact data version used for Table 3 is uncertain. Any of these could move the published values by amounts we cannot estimate. For this reason no difference in Section 3 is attributed to a single cause."),

  // ------------------------------------------------------------- 6
  H1("6 Overall Assessment"),
  H2("6.1 Agreement and disagreement"),
  ...bullets([
    "**Strong agreement:** the ordering of sectors by difficulty. Sector 3 is the hardest sector in both studies (highest MAE, lowest R², F1-macro and accuracy), and the MAE ordering of all five sectors is identical (S2 < S1 < S4 < S5 < S3).",
    "**Close agreement:** accuracy (all differences within ±0.07) and R² in Sectors 2, 4 and 5 (within ±0.03).",
    "**Meaningful differences:** MAE is lower in all five sectors (by 14.2–53.2 %); R² is much higher in Sectors 1 and 3; F1-macro is lower in four sectors, by up to 11.3 % (Sector 4).",
    "**Qualitative differences:** the main drivers of the prediction (calendar and moisture history vs EC and soil temperature) and the water response, which is monotone by construction in the paper's model but not in ours.",
  ]),
  H2("6.2 Strengths of our final work"),
  ...bullets([
    "The evaluation protocol is fully specified (folds, stratification, seeds, aggregation) and every reported value is the mean of five seeds with its standard deviation.",
    "Hyperparameters were tuned inside the training folds only (nested CV), so the outer test folds were not used for tuning.",
    "The added features use past values only, and this is checked by unit tests.",
    "Every number is traceable to recorded task records, and the figures that need a fitted model are produced by refits that reproduce the recorded predictions exactly.",
  ]),
  H2("6.3 Limitations of the comparison"),
  ...bullets([
    "The comparison is indicative: the paper's folds, seed, aggregation and hyperparameters are unknown, and the data behind Table 3 appear to differ from the published files.",
    "All values are cross-validation estimates under a protocol in which adjacent blocks share target readings; none is a held-out test result, and the size of the resulting optimism was not measured.",
    "ET-level-F1 was selected on the same CV that produces its reported scores.",
    "ET-level-F1 takes the planned water over the target window as an input, as the paper's model does, so it predicts the target given an irrigation plan rather than forecasting moisture without one. Its water response is not monotone in two sectors.",
    "Decision-level results (MILP outcomes and water saving) were not reproduced, so nothing is concluded about irrigation performance.",
    "On a different formulation used elsewhere in the project, with a fixed 24-h clock-time target and a chronological split (not reported here), our models did not outperform a no-change (persistence) forecast. The present comparison therefore applies only to the published row-window target under the paper's grouped CV.",
  ]),
  H2("6.4 What can reasonably be concluded"),
  P(`Under the paper's own type of protocol and on the published files, our best final model, ET-level-F1, reaches a lower MAE than the published values in all five sectors and a higher R² and accuracy in four of five. It does not match the published F1-macro in four of five sectors. Its mean is better in ${K.better} of the ${K.total} published cells, one of them a tie at the paper's precision. These results show that a per-sector Extra Trees model with past-data features fits the published target at least as well as the published XGBoost model on most continuous metrics. They do not show that our model is better in general. The protocol details are unknown, the data appear to differ, the evaluation is optimistic for both studies, and our model's water response is not suitable for decision-making in Sectors 3 and 4.`),

  // ------------------------------------------------------------- 7
  H1("7 Conclusion"),
  P(`This document compared the prediction results published by Adamo et al. [1] with the project's documented best final findings, the per-sector Extra Trees model ET-level-F1, under the paper's 3-day grouped cross-validation on the published dataset. Of the ${K.total} sector–metric values of Table 3, our mean is better in ${K.better} (all five MAE values, four of five accuracy and R² values, one of five F1-macro values), with one tie at two decimals. The two studies agree on the relative difficulty of the sectors and disagree on the main predictors and on the shape of the water response. The differences are most plausibly linked to the additional past-moisture and calendar features. They are also affected by documented differences in the data and by protocol details the paper does not state. All results, the paper's and ours, are optimistic cross-validation estimates, so the comparison is indicative rather than a demonstration of superiority. The natural next steps are a purged evaluation that removes the overlap between neighbouring blocks, a monotone constraint on the water input, and a chronological test on new field data.`),

  // ------------------------------------------------------------- refs + appendix
  H1("References"),
  ...[
    "[1] T. Adamo, L. Colizzi, G. Dimauro, E. Guerriero, and N. Lomonte, “Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions,” *Smart Agricultural Technology*, vol. 15, Art. no. 102558, 2026, doi: 10.1016/j.atech.2026.102558. Open access under CC BY-NC-ND 4.0.",
    "[2] T. Adamo, L. Colizzi, G. Dimauro, E. Guerriero, and N. Lomonte, “Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation,” Mendeley Data, V2, 2026, doi: 10.17632/c837v6p8ph.2. Licence CC BY 4.0.",
    "[3] H. Hersbach *et al.*, “The ERA5 global reanalysis,” *Quarterly Journal of the Royal Meteorological Society*, vol. 146, no. 730, pp. 1999–2049, 2020, doi: 10.1002/qj.3803.",
    "[4] Open-Meteo, “Historical Weather API.” [Online]. Available: https://open-meteo.com/en/docs/historical-weather-api (data licence CC BY 4.0).",
    "[5] P. Geurts, D. Ernst, and L. Wehenkel, “Extremely randomized trees,” *Machine Learning*, vol. 63, no. 1, pp. 3–42, 2006, doi: 10.1007/s10994-006-6226-1.",
    "[6] F. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.",
    "[7] S. M. Lundberg *et al.*, “From local explanations to global understanding with explainable AI for trees,” *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56–67, 2020, doi: 10.1038/s42256-019-0138-9.",
    "[8] D. R. Roberts *et al.*, “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,” *Ecography*, vol. 40, no. 8, pp. 913–929, 2017, doi: 10.1111/ecog.02881.",
  ].map((t) => P(t, { align: AlignmentType.LEFT, indent: { left: 440, hanging: 440 } })),
  H1("Appendix A. Evidence Map"),
  P("Every number in this document comes from one of the sources below. No model was trained, tuned or evaluated for it. The two new items (Figure 1 and the evidence CSVs) were produced by `reports/academic_docs/build/collect_evidence.py`, which reads recorded results only and asserts that every ET-level-F1 value equals the committed table `reports/tables/p9_comparison.csv`."),
  table({ widths: [3300, 5726], head: ["Content", "Source"], rows: [
    ["Published Table 3 values; paper figures and statements", "[1], p2irre.pdf: Table 3 (p. 11); Figs. 4–7 (pp. 9–12); Sec. 4.2–4.4 (pp. 8–11); summarised in `reports/PAPER_SPEC.md`"],
    ["Selection of ET-level-F1 as the best final model", "`reports/DECISIONS.md` P-09; `reports/tables/phase4_final_rank.csv`; `reports/REVIEW_PACKET.md` Checkpoint 6"],
    ["ET-level-F1 metrics (Tables 3–8)", "`data/interim/phase4/L0/tasks.jsonl` (tag `v1.1-trackR`) → `reports/academic_docs/evidence/doc1_published_vs_et.csv`; equal to `reports/tables/p9_comparison.csv`"],
    ["Dataset rows, dates, row-window shares (Table 1)", "`reports/tables/p5_dataset.csv`; `reports/DATA_AUDIT.md`"],
    ["Dataset identity and version", "`reports/DECISIONS.md` D-45, P-04; `reports/tables/phase4_dataset_manifest.csv`"],
    ["Class shares (Table 9, Figure 3)", "`reports/tables/p9_class_shares.csv`; paper values from the labels of [1], Fig. 5"],
    ["Sensitivity (Table 10, Figure 4)", "`reports/tables/p9_sensitivity_boxstats.csv`; refit identity `reports/tables/p9_refit_identity.csv`"],
    ["SHAP ranking (Table 11, Figure 5)", "`reports/tables/p9_shap_global.csv`; paper order from [1], Fig. 7 (as listed in `PAPER_SPEC.md` §6.1)"],
    ["Protocol settings (Table 2)", "`configs/phase4.yaml`, `configs/phase1.yaml`, `src/models/phase4.py`, `src/models/zoo.py`, `reports/ASSUMPTIONS.md` A-05 to A-08"],
    ["Selection-effect check; qualitative clock-time-target limitation", "`reports/DECISIONS.md` D-50 / R-56 and P-01; `reports/REPORT.md` §11"],
  ], align: ["l", "l"] }),
  caption("Table", 13, "Evidence map for Document 1."),
];

const doc = makeDoc("Original paper vs our best findings: Adamo et al. (2026) and ET-level-F1", body);
save(doc, path.join(L.ROOT, "reports", "academic_docs", "01_Original_Paper_vs_Our_Best_Findings.docx"));
