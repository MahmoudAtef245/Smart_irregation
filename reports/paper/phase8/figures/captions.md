# Figure captions (step 8.2)

Figures: `<name>.png` (300 dpi) and `<name>.pdf`. No figure numbers are used in the images or the file names; numbering is left to the manuscript.

## Colours (Okabe–Ito, colour-blind safe; one fixed colour per configuration)

| configuration | colour | line |
|---|---|---|
| ET-Eng-M-Res24 | #0072B2 | solid |
| ET-Eng-M | #D55E00 | solid |
| ENS (ET-Eng-M + XGB-Eng-M) | #CC79A7 | solid |
| XGB-Eng-M | #009E73 | solid |
| XGB-Base-M | #E69F00 | solid |
| Ridge-Eng | #56B4E9 | solid |
| Ridge-Base | #F0E442 | solid |
| Persist-24h | #999999 | dashed |
| Persist-Last | #999999 | dotted |

Unconstrained models (ET-Eng, XGB-Eng) use their constrained counterpart's colour with dashed lines and open markers. Observed data: black. Protocols: purged CV = filled markers / solid lines, grouped CV = open markers / dashed lines where both appear.


## `soil_moisture_by_sector`

Soil moisture (% VWC) of every row of the published preprocessed file, per sector (S1–S5). Dashed lines: the sector thresholds PWP, MADP, FC and SP from the dataset documentation, which define the five classes Danger, Stress, Optimal, Excess and Saturation. Sector 3 ends in late June (probe failure, as documented with the dataset).


## `mae_r2_by_model_and_sector`

MAE (top, log scale) and R² (bottom) per model and sector, mean ± SD over seeds 42–46 of the fold-mean metric. Left: purged CV (primary protocol; sector 3 not estimable under the purge). Right: grouped CV (standard but optimistic). ET-Eng-M-Res24 is the main model, ET-Eng-M the main comparison model; ENS (ET-Eng-M + XGB-Eng-M) is the candidate selected by the pre-registered Phase 7 rule (post hoc). Grey dashed line: Persist-24h; grey dotted line: Persist-Last (no training, identical under both protocols). R² values below 0 are listed as text in the panel. Source: summary_all.csv.


## `feature_vs_algorithm_effect`

Seed-paired MAE differences per sector (mean ± SD over seeds 42–46): the feature effect (engineered inputs, XGB-Eng-M − XGB-Base-M), the algorithm effect (monotone Extra Trees vs monotone XGBoost on the same inputs, ET-Eng-M − XGB-Eng-M) and the residual target (ET-Eng-M-Res24 − ET-Eng-M). Left: purged CV (sectors 1, 2, 4, 5); right: grouped CV (sectors 1–5). Negative values favour the first model. Source: ablation_effects.csv.


## `water_response_constrained_vs_unconstrained`

Response of the predicted soil moisture to added planned irrigation, constrained (solid, filled markers) vs unconstrained models (dashed, open markers; drawn in the colour of their constrained counterpart). Left: share of test rows in which more water lowers the prediction; right: median predicted change. Both are means over sectors 1–5 of the per-sector values. Refits of the seed-42 grouped-CV fold models (Kaggle), each reproducing its recorded test predictions exactly. Source: water_response.csv.


## `predicted_vs_observed_res24_and_et_eng_m`

Predicted vs observed target (mean soil moisture of the next 144 rows, % VWC), out of fold: purged CV, seed 42, where every row is predicted exactly once by the fold model that did not see it. Top: ET-Eng-M-Res24 (main model); bottom: ET-Eng-M. Line: y = x. MAE and R² are the fold means of seed 42. Recorded predictions (no refit). Sector 3 is not estimable under the purge.


## `shap_importance_res24_and_et_eng_m`

Global SHAP importance (mean |SHAP|) of the 12 most important inputs, purged CV, seed-42 fold models; bars: unweighted mean over sectors 1, 2, 4, 5; markers: per sector. Left: ET-Eng-M-Res24 — the explained output is its tree part, i.e. the residual over the 24-h mean o(t), which itself is not attributed. Right: ET-Eng-M. The left panel explains only the correction on top of the 24-h mean, which is why its scale is about seven to ten times smaller (ET-Eng-M / ET-Eng-M-Res24: largest input 9.7, sum over all inputs 7.3); the x-axes differ. TreeExplainer on up to 500 test rows per fold (numpy default_rng(42)). Refit note: all 40 fold models were refitted from their recorded hyperparameters and reproduce their recorded test predictions exactly (max |refit − record| = 0e+00); refitted ET-Eng-M on Kaggle (its laptop refits did not all reproduce their records, so the laptop result is not used); ET-Eng-M-Res24 on the laptop. Source: shap_importance.csv.


## `purged_vs_grouped_mae`

MAE under grouped CV (open markers) and purged CV (filled markers), unweighted mean of sectors 1, 2, 4, 5, mean ± SD over seeds 42–46. Grey dashed line: Persist-24h (no training, so the same under both protocols). The purge keeps 72.9 [62.5, 82.5] % of the outer training rows (mean [min, max] over purged tasks), so part of every rise may come from less training data; the residual model ET-Eng-M-Res24 loses the same share of rows but its error rises much less, which suggests — it does not prove — that most of ET-Eng-M's rise comes from leakage. Source: purged_vs_grouped.csv, summary_all.csv.


## `per_class_f1_res24_and_et_eng_m`

Per-class F1 under purged CV (seeds 42–46; fold value, mean over the folds where the class is a label, then mean ± SD over seeds), ET-Eng-M-Res24 vs ET-Eng-M, sectors 1, 2, 4, 5. Classes absent from a sector's target are not shown. A class with no rows in a fold's purged training rows cannot be predicted from that fold (rare_class_training_rows.csv). Source: per_class_f1.csv.


## `confusion_matrices_res24_and_et_eng_m`

Confusion matrices of the agronomic classes under purged CV, pooled over the outer folds of seeds 42–46 (each row counted once per seed), row-normalised (%; cells below 0.5 % blank). Top: ET-Eng-M-Res24; bottom: ET-Eng-M. n = rows of the true class over the five seeds. Class abbreviations: Dan = Danger, Str = Stress, Opt = Optimal, Exc = Excess, Sat = Saturation. Recorded predictions (no refit). Source: confusion_purged.csv.


## `water_response_purged_grouped_observed`

Predicted rise of the target when planned irrigation is added (median over all test rows of the refitted fold models; solid: purged CV, seed 47; dashed, open markers: grouped CV, seed 42) for ET-Eng-M-Res24 and ET-Eng-M, next to the observed change after irrigation events (black diamonds: median, bars: interquartile range; numbers above each panel = events in the bin). Observed effect = median change of the 144-row mean soil moisture after the events of a volume bin minus the median drift of rows without planned water; bins (litres): (0, 22], (22, 49.5], (49.5, 99], (99, 165], (165, 231], drawn at +10, +30, +60, +120 and +180 min × 1.1 L/min; bins with fewer than 5 events are not shown. The observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do not grow with volume: they are a plausibility reference, not ground truth. The monotone constraint guarantees the direction of the response; its magnitude is not reliably identified from these observational data. Refit note: every refit reproduces its recorded test predictions exactly (Kaggle). Sector 3 has no usable reference and is not estimable under the purge. Source: water_response.csv, observed_irrigation_bins.csv, water_response_vs_observed.csv.
