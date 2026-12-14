# Experimental design

| paper name | ID | algorithm | features | monotone in planned water | target | weights | selection | protocols | role |
|---|---|---|---|---|---|---|---|---|---|
| ET-Eng-M-Res24 | E-res / E-res-pg | Extra Trees | F1 | yes | y − o(t), o(t) = 24-h mean (Persist-24h) | no | inner MAE | both | main model (P8-D24 rule; defined after the step 8.1 results, confirmed on seeds 47–51) |
| ET-Eng-M | E / E-pg | Extra Trees | F1 | yes | level | no | inner MAE | both | main comparison model |
| ENS (ET-Eng-M + XGB-Eng-M) | ENS / ENS-pg | 0.5 × XGB-Eng-M + 0.5 × ET-Eng-M | F1 | yes (both members) | level | no | fixed weights | both | candidate selected by the pre-registered Phase 7 rule (post hoc) |
| XGB-Base-M | A / A-pg | XGBoost | F0 | yes | level | no | inner MAE | both | ablation |
| XGB-Eng-M | B / B-pg | XGBoost | F1 | yes | level | no | inner MAE | both | ablation; ENS member |
| ET-Base | C | Extra Trees | F0 | no | level | no | inner MAE | grouped CV | ablation |
| ET-Eng | D (= D-rt) | Extra Trees | F1 | no | level | no | inner MAE | grouped CV | ablation |
| XGB-Eng | F | XGBoost | F1 | no | level | no | inner MAE | grouped CV | ablation |
| ET-Eng-W | D-w | Extra Trees | F1 | no | level | class weights | inner MAE | grouped CV | F1 strategy |
| ET-Eng-M-W | E-w | Extra Trees | F1 | yes | level | class weights | inner MAE | grouped CV | F1 strategy |
| ET-Eng-F1sel | D-f1sel | Extra Trees | F1 | no | level | no | F1-aware trial choice | grouped CV | F1 strategy |
| ET-Eng-M-F1sel | E-f1sel | Extra Trees | F1 | yes | level | no | F1-aware trial choice | grouped CV | F1 strategy |
| ET-Eng-M-ResLast | E-RL / E-RL-pg | Extra Trees | F1 | yes | y − soil_moisture(t) | no | inner MAE | both | exploratory (not confirmed on fresh seeds) |
| Ridge-Base | Ridge-Base-ext(-pg) | Ridge (one-hot + median impute + scale) | F0 | no | level | no | alpha grid 10^−3 … 10^5, inner MAE | both | baseline |
| Ridge-Eng | Ridge-Eng-ext(-pg) | Ridge (one-hot + median impute + scale) | F1 | no | level | no | alpha grid 10^−3 … 10^5, inner MAE | both | baseline |
| Persist-24h | Persist-24h | mean of the past 24 h (sm_mean_24h; soil_moisture(t) where missing) | — | no water input | — | — | none | both | baseline (main comparison) |
| Persist-Last | Persist-Last | soil_moisture(t) | — | no water input | — | — | none | both | baseline |

All models: per sector; 5 outer folds (3-day groups, stratified on the target class), 3 inner folds, 30 Optuna TPE trials on the mean inner MAE; seeds 42–46 (47–51 for confirmation). Purged CV: 143 rows removed on each side of every test block, in the outer and the inner training folds.
