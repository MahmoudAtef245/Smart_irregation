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

## Step 7.3: F1-macro audit (3a), class weights (3b), F1-aware trial choice (3c) (2026-12-13)

### What ran
- **3a** (no training): the F1-macro definition audit on the step 7.2 records of A–E. Code fixed before results (`64910b8`, P7-D20).
  Tables: `phase7_3a.md`, `phase7_3a_definitions.csv`, `phase7_3a_per_class.csv`, `phase7_3a_confusion.csv`, `phase7_3a_class_counts.csv`, `phase7_3a_rare_class_training.csv`. The reviewer requests after step 7.2 are in `phase7_review72.md`.
- **3b and the D-rt re-tune**: 6 private Kaggle sessions (code `8e2fbce`, dataset `code-data`), 375 tasks: D-w, E-w and D-rt × 5 sectors × seeds 42–46 × 5 folds, 30 trials each. All sessions ended COMPLETE.
- **3c**: 1 private Kaggle session (`farmguard-phase7-s73-f1sel`, 0.20 h), 250 tasks: E-f1sel and D-f1sel, with no tuning. Each task re-chooses a trial from the recorded trials of its base (E from step 7.2; D-rt from this step) with the pre-registered rule (inner MAE ≤ 1.05 × best, then highest inner F1), and refits it on the outer training fold.
- Merged: 1375 records. The record-level append-only check confirms that the 15 gate records and the 750 step 7.2 records are present and unchanged, with no duplicate keys.
- Analysis code fixed before results (`64910b8`, `8df369e`): `python -m src.evaluation.phase7_analysis73 --stage 3bc`.
- B-w and B-f1sel were not run (P7-D19: E is the best monotone configuration, so 3b and 3c use D and E).

### D-rt equals step 7.2 D (the criterion of P7-D19)
`phase7_73_drt_check.csv`, `phase7_73_drt_vs_d_metrics.csv`:
- D-rt is identical to step 7.2 D in all 125 tasks (max |Δ prediction| = 0), and therefore in every sector and metric (all differences 0).
- The 3c change for D, D-f1sel − D-rt, therefore compares two trial-choice rules over the same trials.
- Against the Phase 4 laptop records (reported only, P7-D17), D-rt is identical in 68 of 125 tasks (max |Δp| = 4.62 % VWC), the same as step 7.2 D.

### Table 3 cells at the paper's precision
`phase7_73_win_tie_loss.csv`. Out of 20 cells, a cell is a win, tie or loss at 2 d.p. The last column counts cells where the unrounded mean is better. A = the paper's architecture tuned with our search space, not the authors' unpublished hyperparameters.

| config | wins | ties | losses | better, unrounded |
|---|---|---|---|---|
| A (step 7.2) | 4 | 3 | 13 | 6 |
| D (step 7.2) = D-rt | 13 | 1 | 6 | 14 |
| E (step 7.2) | 13 | 3 | 4 | 15 |
| D-w | 13 | 3 | 4 | 15 |
| E-w | 12 | 3 | 5 | 13 |
| D-f1sel | 13 | 1 | 6 | 14 |
| E-f1sel | 13 | 3 | 4 | 14 |

F1-macro beats the published value in sector 3 only, for every configuration (`phase7_73_table3_counts.csv`). Neither change turns another F1 cell.

### 3b: class weights
Seed-paired differences: `phase7_73_changes.csv`. MAE in % VWC; negative MAE = the weighted model is better.

| change | ΔF1 (mean over sectors) | ΔMAE (mean over sectors) | largest effects |
|---|---|---|---|
| D-w − D | +0.003 | +0.117 | S2 F1 +0.032 (4/5 seeds better); S3 MAE +0.588 (0/5 better) |
| E-w − E | −0.005 | +0.155 | S3 MAE +0.665 (0/5 better); F1 lower in every sector |

Per-class F1 (`phase7_73_weights_per_class.csv`), with S2 Stress highlighted:
- **ET (D → D-w):** S2 Stress F1 rises from 0.741 to 0.828 (+0.087). This is the class where weights could plausibly help.
- **Monotone ET (E → E-w):** S2 Stress F1 is 0.818 → 0.810 (−0.008).
- **S3 Stress and S4 Saturation stay at 0 in all four.** These classes have no training rows (step 7.3a rare-class check), so no weight can reach them.

Reading:
- Weights buy F1 for unconstrained ET in sector 2 but cost MAE in sector 3. In S3 they make E-w lose the MAE cell (3.756 vs 3.69 published).
- For the monotone model, weights do not help on either metric.
- The S2 F1 cell stays below the published 0.97 (D-w 0.925).

### 3c: F1-aware trial choice
- The F1-aware rule picks the same trial as the MAE rule in 4–8 of 25 tasks per sector (`phase7_73_f1sel_choice.csv`).
- Where it differs, the outer-fold effect is negligible:
  - D-f1sel − D-rt: ΔF1 −0.001, ΔMAE +0.003;
  - E-f1sel − E: ΔF1 −0.001, ΔMAE +0.025.
- No sector shows a consistent F1 gain; the best is 3/5 seeds.

### Water response (`phase7_73_water_identity.csv`, `phase7_73_water_boxstats.csv`, `phase7_73_water_deltas.csv.gz`)
Seed 42 refits on Kaggle (code `32f1d9f`, private session `farmguard-phase7-s73-water`, 0.07 h; records dataset
`farmguard-phase7-water73-records` = the 100 seed-42 records of D-w, E-w, D-f1sel, E-f1sel): 100 refits, each
reproduced its recorded test predictions exactly (max |Δ| = 0). Same water amounts as step 7.2 (10–180 min × 1.1 L/min).
The step 7.2 water tables (`phase7_water_*`) are unchanged; these tables carry the `phase7_73_` prefix.

| config | monotone | share of test rows whose prediction falls when water is added (min–max over sector × amount) |
|---|---|---|
| E-w, E-f1sel | yes | 0.0 % – 0.0 % |
| D-w | no | 14.2 % – 53.8 % |
| D-f1sel | no | 13.5 % – 51.5 % |

As in step 7.2, only the monotone variants are usable for irrigation decisions; weights and the F1-aware choice
do not change that.

### Summary
- Neither class weights nor the F1-aware trial choice closes the F1-macro gap. F1 still beats the published value only in sector 3, in every configuration.
- The 3a audit locates the gap:
  - **Sectors 3 and 4:** whole classes (S3 Stress, S4 Saturation) have no training rows in the folds that test them, so no model predicts them.
  - **Sector 2:** the gap is mostly the Stress class (F1 0.74–0.83). That is the one place where weights help unconstrained ET (+0.087), at a cost in sector 3 MAE.
- E (monotone ET, F1 features) remains the configuration with the most cells beaten (15 unrounded; 13 wins, 3 ties, 4 losses), and D-w ties it on the unrounded count. Its weighted and F1-aware variants do not improve on it.
- **3c:** the F1-aware rule chose a different trial from the MAE rule in most tasks (17–21 of 25 per sector), yet F1 changed by only about 0.001 on average. The F1-macro gap is therefore not a tuning problem.
- **D-w: report only, no new variant** (member, 2026-12-13, P7-D24). E already reaches S2 Stress F1 0.818 without weights, close to D-w's 0.828; E-w already tested the monotone model with weights; and a variant designed after seeing these results would be post hoc.
- These are seeds 42–46 only; nothing here is a new final model. Confirmation on seeds 47–51 happens only in step 7.5, with approval.

## Step 7.4: equal-weight ensemble of B and E (2026-12-13)

### What ran
- Nothing was trained.
- **ENS = 0.5 × B + 0.5 × E**, built from the recorded out-of-fold predictions of step 7.2 (seeds 42–46, the same outer folds). The weights are not tuned. Metrics come from the record metric code, aggregated per fold, then per seed.
- **Members** (P7-D23, fixed before any result): B is the best monotone XGB (mean sector MAE 1.5259 vs A 2.1538); E is the best monotone ET (1.4077 vs E-f1sel 1.4329, E-w 1.5623).
- **Checks:** both members hold identical test rows in every fold. B's and E's metrics, recomputed from their predictions, equal the records (max deviation 0), and their win / tie / loss rows equal the step 7.2 table.
- **Command:** `python -m src.evaluation.phase7_ensemble74` (code committed before results, `047825f`). Tables: `phase7_74*.csv`, `phase7_74.md`.

### Table 3 cells at the paper's precision (`phase7_74_win_tie_loss.csv`; 20 cells)
| config | wins | ties | losses | better, unrounded |
|---|---|---|---|---|
| B | 13 | 3 | 4 | 14 |
| E | 13 | 3 | 4 | 15 |
| **ENS** | **14** | **3** | **3** | **15** |

Only two cells differ from E, both in sector 5:
- F1: loss → tie (0.98 at 2 d.p.);
- R²: tie → win.

ENS's three losses are F1 in S1, S2 and S4. Its ties are S2 Accuracy, S2 R² and S5 F1.

### ENS − E, seed-paired (`phase7_74_changes.csv`; MAE in % VWC, negative = ENS better)
| sector | ΔMAE | ENS better (seeds) | ΔF1 | ENS better (seeds) |
|---|---|---|---|---|
| 1 | −0.033 | 5/5 | +0.002 | 3/5 |
| 2 | −0.011 | 4/5 | +0.004 | 3/5 |
| 3 | +0.047 | 2/5 | −0.015 | 1/5 |
| 4 | −0.084 | 5/5 | −0.000 | 2/5 |
| 5 | −0.159 | 5/5 | +0.005 | 5/5 |
| mean over sectors | −0.048 | — | −0.001 | — |

ENS lowers MAE in 4 of 5 sectors; sector 3 is the exception. Its effect on F1 is mixed and small.

### Water check
- **Method:** the step 7.2 refits of B and E are exact (seed 42). Because the ensemble is linear in its members, Δ_ENS = 0.5 Δ_B + 0.5 Δ_E row by row (`phase7_74_water_boxstats.csv`).
- **Result:** the share of negative Δ is 0 % in every sector and water amount. **Passed.**
- The median rise in the prediction, averaged over sectors, is 0.21 / 0.51 / 0.74 / 1.00 / 1.37 % VWC for 10 / 30 / 60 / 120 / 180 min.

### Candidate decision (P7-D23)
| condition | ENS | E | holds |
|---|---|---|---|
| (1) lower mean sector MAE than E | 1.3596 | 1.4077 | yes |
| (2) no more Table 3 losses at 2 d.p. than E | 3 | 4 | yes |
| (3) passes the water check | pass | pass | yes |

**The candidate for step 7.5 is ENS.** Per P7-D24, B and E (the members) and A run on seeds 47–51.

**Caveat:** the members were chosen on the same folds that are reported here (as D-41), so these ENS numbers are slightly optimistic. Seeds 47–51 test that.
