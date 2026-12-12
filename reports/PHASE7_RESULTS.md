# Phase 7 results

Every number below is copied from a table in `reports/tables/` (named next to it), which is computed from the task
records `data/interim/phase7/L0/tasks.jsonl`. Published values are from Adamo et al. (2026), Table 3, p. 11.
Phase 4 / P-09 results are unchanged. No new final model is declared.

## Step 7.2: ablation A–F and water response (2026-12-12)

### What ran
- 750 tasks = 6 configurations × 5 sectors × seeds 42–46 × 5 outer folds; Track R, L0, 30 Optuna trials,
  pre-registered protocol (P7-D01 … P7-D15). Platform: Kaggle (Python 3.13.18, 4 CPUs), code commit `8e2fbce`,
  7 private sessions. Output zips and SHA-256 in the review packet.
- Merge (`phase7_merge --expect full:A,B,C,D,E,F --allow-identical-repeats`): 750 complete records, one commit, one
  environment. The 15 gate tasks run a second time on Kaggle (D S2, D S3, F S3, seed 42) gave identical
  predictions and hyperparameters: Kaggle reproduces itself.
- Analysis code fixed before any result was read (commit `32f1d9f`, P7-D18).
- Per P7-D17 every configuration, D and F included, is compared within Kaggle. R (the reproduction) is the Phase 4
  L0 record (laptop); the water stage refitted R on Kaggle and it reproduced every Phase 4 prediction exactly
  (max |Δ| = 0, 25/25 folds), so R is a valid reference on both platforms.

| ID | Algorithm | Features | Monotone on water |
|---|---|---|---|
| A | XGBoost | F0 (paper inputs) | yes |
| B | XGBoost | F1 (F0 + engineered) | yes |
| C | Extra Trees | F0 | no |
| D | Extra Trees | F1 | no |
| E | Extra Trees | F1 | yes |
| F | XGBoost | F1 | no |

### Table 3 cells beaten (`phase7_ablation_table3_counts.csv`; 20 cells = 5 sectors × F1, Accuracy, MAE, R²)

| count | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| cells where the mean beats the published value | 6 | 14 | 6 | 14 | **15** | 13 |
| … F1-macro | 0 | 0 | 0 | 1 | 1 | 0 |
| … Accuracy | 1 | 5 | 1 | 4 | 5 | 4 |
| … MAE | 3 | 5 | 3 | 5 | 5 | 5 |
| … R² | 2 | 4 | 2 | 4 | 4 | 4 |
| cells not better but equal at 2 d.p. | 1 | 2 | 0 | 0 | 1 | 2 |
| better than the reproduction in all 5 seeds | 3 | 20 | 14 | 18 | 19 | 18 |

For reference, the Phase 4 laptop records give 14 cells for D and 14 for F (`phase7_D_table3.md`,
`phase7_F_table3.md`). On Kaggle D gives 14 again and F 13; the difference is the platform effect recorded in P7-D17.
Full per-cell tables: `phase7_ablation_table3.md`. Figure: `reports/figures/phase7_ablation_table3.png/.pdf`.

F1-macro remains the metric where the paper is not beaten: only D and E beat it, and only in sector 3
(E 0.710 ± 0.010 vs 0.66). In sectors 1 and 5, B, E and F are within 0.01 of the published value (0.97 / 0.98):
B 0.965 / 0.975, E 0.961 / 0.970, F 0.965 / 0.976.

### Paired effects (`phase7_ablation_decomposition.csv`; mean over sectors of the seed-paired differences)

| effect | F1-macro | Accuracy | MAE (% VWC) | R² | sectors where the first config is better in 5/5 seeds (F1 / Acc / MAE / R²) |
|---|---|---|---|---|---|
| feature, XGB-mono (B − A) | +0.0613 | +0.0457 | −0.6279 | +0.0556 | 5 / 5 / 5 / 4 |
| feature, ET (D − C) | +0.0469 | +0.0423 | −0.6081 | +0.0536 | 5 / 5 / 5 / 5 |
| algorithm, F0 (C − A) | +0.0233 | +0.0157 | −0.1960 | +0.0152 | 2 / 2 / 4 / 4 |
| algorithm, F1 (D − B) | +0.0089 | +0.0122 | −0.1763 | +0.0132 | 2 / 2 / 1 / 1 |
| constraint, ET (E − D) | +0.0043 | +0.0008 | +0.0581 | −0.0029 | 1 / 1 / 1 / 1 |
| constraint, XGB (B − F) | +0.0046 | +0.0019 | +0.0003 | +0.0019 | 0 / 0 / 0 / 0 |

Reading (MAE: negative = first configuration better):
- **Features** are the largest and most consistent effect: F1 features improve every metric in every sector in
  all 5 seeds (one exception: B − A on R² in one sector).
- **Algorithm**: Extra Trees is better than XGBoost on average, but less consistently across sectors; most of the
  gain is in sector 3 (figure `phase7_ablation_effects`).
- **Monotone constraint**: close to zero on average for both algorithms (|ΔMAE| ≤ 0.06 % VWC, |ΔF1| ≤ 0.005),
  not consistent in sign across sectors.

### Water response (`phase7_water_identity.csv`, `phase7_water_boxstats.csv`, `phase7_water_deltas.csv.gz`)
Seed 42 refits on Kaggle (code `32f1d9f`, private session `farmguard-phase7-s72-water`, 0.10 h): 175 refits
(A–F and R × 5 sectors × 5 folds), each reproduced its recorded test predictions exactly (max |Δ| = 0).
Water added: 10, 30, 60, 120, 180 min × 1.1 L/min.

| config | monotone | share of test rows whose prediction falls when water is added (min–max over sector × amount) |
|---|---|---|
| R, A, B, E | yes | 0.0 % – 0.0 % |
| C | no | 14.2 % – 49.8 % |
| D | no | 13.7 % – 53.8 % |
| F | no | 5.8 % – 52.0 % |

The unconstrained models (C, D, F) predict *drier* soil after added water for between 6 % and 54 % of the
test rows, depending on sector and amount, so they cannot drive irrigation decisions as they are. The monotone
models never do. Figure: `reports/figures/phase7_water_response.png/.pdf` (medians and IQR; the IQR shows the
spread, the table above the sign).

### Summary
- E (Extra Trees, F1, monotone on water) has the most Table 3 cells where its mean beats the published value
  (15/20), is better than the reproduction in all 5 seeds in 19/20 cells, and never lowers its prediction when
  water is added.
- The constraint costs essentially no accuracy, so among the F1 models the monotone ones (B, E) match or beat the
  unconstrained ones (F, D) on cells beaten (14 vs 13, 15 vs 14).
- F1-macro is still below the published value in 4 of 5 sectors for every configuration.
- This is an ablation on seeds 42–46 only; any choice among A–F is confirmed on seeds 47–51 only in step 7.5,
  with approval. Nothing here is a new final model.
