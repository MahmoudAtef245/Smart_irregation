# Figure map: the paper's prediction-model figures → our figures

Paper: Adamo et al., *Smart Agricultural Technology* 15 (2026) 102558. Inventory and the "concerns the prediction model" column: `reports/PAPER_SPEC.md` §"Inventory of figures and tables". All our figures are in `reports/figures/` as PNG (300 dpi) and PDF.

## Paper items that concern the prediction model

| Paper item (page) | What it shows in the paper | Our equivalent | What differs |
|---|---|---|---|
| **Table 3** (p. 11) | F1-Macro, Accuracy, MAE, R² of the best model per sector (3-day stratified group CV) | `tables/phase1_reproduction.md` (reproduction under the paper's protocol, Track R); `tables/phase3_vs_paper.csv` and `tables/phase3_results.md` (Table 3 next to our test values, **indicative**); `figures/phase3_mae_per_sector.png` (MAE per sector, all Phase 3 models) | Our test values use the true 24-h target, a chronological split and corrected data (Track M); the paper's use a 24-h row-window mean and a shuffled group CV (R-01, R-26) |
| **Fig. 5** (p. 10) | Pie charts: agronomic-class distribution of the target per sector | `figures/phase3_class_distribution.png`: class shares of the actual 24-h target and of the winner's and best-Adamo's predictions, in-season test, per sector | Stacked bars instead of pies (shares are easier to compare); test period instead of the training data; true 24-h target |
| **Fig. 6** (p. 11) | Box plots of the predicted moisture gain for +10 / 30 / 60 / 120 / 180 min of irrigation, per sector | `figures/phase3_sensitivity.png`: the same five scenarios on the in-season test rows for M1, M2, M3, M4, M6; for the water-timing models the pulse is placed in the first hour and in the last hour of the 24-h window | Computed inside the single Phase 3 run (D-30); added minutes × the Track M flow rate (S5 0.4 L/min) |
| **Fig. 7** (p. 12) | Global mean \|SHAP\| per feature, aggregated over sectors | `figures/phase3_shap.png`: mean \|SHAP\| and SHAP summary for the tree models (M3 LightGBM-Δ, M4 Adamo-type XGBoost), in-season test rows; `figures/phase3_permutation_importance.png` for every trained model | Per model rather than one bar chart; M3's SHAP is of its Δ output |

## Paper items that do not concern the prediction model

Fig. 1–3 (concepts, schedule diagram, photos), Fig. 4 (cleaning; our counterpart is the Phase 1 fault-rule figure `figures/phase1_fault_rule.png`), Fig. 8–11 (decision-level results of the MILP), Tables 1–2 (context and thresholds; Table 2 is used for F1 / Accuracy). No equivalents are made: this project does not re-run the MILP.

## Figures required by CLAUDE.md Phase 3 (b)

| Required figure | File |
|---|---|
| Predicted vs actual with y = x, one panel per sector | `phase3_pred_vs_actual.png` |
| Actual vs winner vs Adamo, test period, per sector | `phase3_timeseries.png` (also persistence) |
| Residual histogram; residuals vs predicted | `phase3_residuals.png` (two panels) |
| Error per sector | `phase3_mae_per_sector.png` |
| Error vs horizon | not applicable: single 24-h horizon (D-33) |
| Permutation importance and SHAP summary (tree models) | `phase3_permutation_importance.png`, `phase3_shap.png` |
| Learning curve | `phase3_learning_curve.png` (validation split, D-33) |
| Final model-comparison bar chart with error bars | `phase3_comparison_ci.png` (MAE − MAE persistence, block-bootstrap 95 % CI) |
| Confusion matrices (F1-Macro / Accuracy classes) | `phase3_confusion.png` |
| Measured water response by lag (Stage C) | `phase2_response_curve.png`, `phase2_event_response_explore.png` |
