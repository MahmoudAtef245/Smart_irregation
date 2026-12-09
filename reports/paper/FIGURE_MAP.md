# Figure map (P-09): source-paper figure → our file

**Sources.**
- Source paper: Adamo et al., *Smart Agricultural Technology* 15 (2026) 102558.
- Figure inventory and the "about the prediction model" column: `reports/PAPER_SPEC.md` §7.

**Where the files are.**
- `paper/` = `reports/paper/figures/`: ET-level-F1 only, for `METHODS_AND_RESULTS.md`.
- `supervisor/` = `reports/supervisor/figures/`: the reproduction of the paper's model and ET-level-F1 side by side, for `COMPARISON.md`.
- Every file exists as PNG (300 dpi) and PDF.

**Settings.** Everything is at L0: the published files, the published target and the paper's 3-day group CV. **"Refit"** = a model refitted with recorded hyperparameters (DECISIONS D-51); the figure says so in its title.

| Source paper item (page) | What it shows | About the prediction model? | Our file(s) | Same chart type / axes / units? | Refit? |
|---|---|---|---|---|---|
| Fig. 1 (p. 4) | Moisture states and thresholds (illustration) | No | not reproduced: an illustration, no data | — | — |
| Fig. 2 (p. 5) | Structure of an irrigation period (diagram) | No | not reproduced: a diagram, no data | — | — |
| Fig. 3 (p. 7) | Photos of the sectors | No | not reproduced: photographs | — | — |
| Fig. 4 (p. 9) | Soil moisture per sector, retained vs discarded by cleaning | Data (input to the model) | paper/`fig4_dataset_soil_moisture` | Same axes (date; soil moisture, % VWC, 0–100) and one panel per sector. **Only retained rows**: the published preprocessed files do not contain the discarded readings | No model |
| Fig. 5 (p. 10) | Pie charts: agronomic-class distribution of the target per sector | Yes | paper/`fig5_class_distribution` (target and ET out-of-fold predictions); supervisor/`A_fig5_side_by_side` (target, reproduction, ET) | Same: pies, one per sector, five classes. A second (and third) row adds the predictions | No: recorded out-of-fold predictions |
| Fig. 6 (p. 11) | Box plots: predicted Δ_VWC for +10/30/60/120/180 min per sector | Yes | paper/`fig6_sensitivity`; supervisor/`A_fig6_side_by_side` | Same: x = irrigation scenario (min), y = predicted VWC gain (% VWC), one box per scenario and sector. Outliers not drawn; ◆ = mean | **Refit**: out-of-fold, seed 42, recorded hyperparameters per fold |
| Fig. 7 (p. 12) | Global mean \|SHAP\| per feature, aggregated over sectors | Yes | paper/`fig7_shap_global`; supervisor/`A_fig7_side_by_side` | Same: horizontal bars, x = mean \|SHAP value\| (% VWC), y = feature. Aggregation = unweighted mean over sectors (A-28; the paper does not state its aggregation) | **Refit**: one per sector on all rows |
| Fig. 8 (p. 13) | Class counts of the MILP outcomes per strategy | No (decision) | **not reproduced: needs the optimisation model** | — | — |
| Fig. 9 (p. 14) | Subclass breakdown per strategy | No (decision) | **not reproduced: needs the optimisation model** | — | — |
| Fig. 10 (p. 14) | Total water per strategy | No (decision) | **not reproduced: needs the optimisation model** | — | — |
| Fig. 11 (p. 15) | Water per sector per strategy | No (decision) | **not reproduced: needs the optimisation model** | — | — |
| Table 3 (p. 11) | F1-macro, accuracy, MAE, R² per sector | Yes | supervisor/`A_table3_side_by_side` (published ◆, reproduction, ET; plus RMSE); paper/`figS4_et_metrics_per_sector` (ET only). Tables: `reports/tables/p9_comparison.md`, `p9_et_l0.md` | A figure of a table; RMSE added | No |

## Additional figures (not in the source paper)

| File | Content | Refit? |
|---|---|---|
| paper/`figS1_et_shap_summary` | SHAP summary (beeswarm-style) per sector, top 15 features, coloured by feature value | **Refit**: one per sector on all rows |
| paper/`figS2_et_feature_importance` | Impurity (MDI) importance, features × sectors | **Refit**: same models as S1 |
| paper/`figS3_et_pred_vs_target` | Out-of-fold prediction vs target, seed 42, with the line y = x | No |
| paper/`figS4_et_metrics_per_sector` | Five metrics per sector, mean ± std over 5 seeds | No |
