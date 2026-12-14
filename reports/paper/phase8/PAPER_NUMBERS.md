# Paper numbers, methods and evidence map (step 8.2)

This file belongs to the paper material in `reports/paper/phase8/`. Every number in the key messages, the caveats
and the figure captions is listed in the **evidence map** (§8, also `paper_numbers.csv`) with its source file and
selection. The paper is a self-contained study of our own models on one public dataset. It makes **no comparison
with any other study's results** (P8-D22). **Data:** the multi-sector precision-irrigation dataset on Mendeley Data,
DOI 10.17632/c837v6p8ph, CC BY 4.0 (cited as the data source; the target definition and the class thresholds are
taken from the dataset documentation).

## 1. Names

| paper name | record ID | description |
|---|---|---|
| ET-Eng-M-Res24 | E-res | monotone Extra Trees on F1, residual target over the 24-h mean (arm R24); main model |
| ET-Eng-M | E | monotone Extra Trees, F1; main comparison model |
| ENS (ET-Eng-M + XGB-Eng-M) | ENS | 0.5 × XGB-Eng-M + 0.5 × ET-Eng-M |
| XGB-Base-M | A | monotone XGBoost, F0 |
| XGB-Eng-M | B | monotone XGBoost, F1 |
| ET-Base | C | Extra Trees, F0 |
| ET-Eng | D | Extra Trees, F1 (= D-rt, identical in 125/125 tasks) |
| XGB-Eng | F | XGBoost, F1 |
| ET-Eng-W | D-w | ET-Eng with class weights |
| ET-Eng-M-W | E-w | ET-Eng-M with class weights |
| ET-Eng-F1sel | D-f1sel | ET-Eng, F1-aware trial choice |
| ET-Eng-M-F1sel | E-f1sel | ET-Eng-M, F1-aware trial choice |
| ET-Eng-M-ResLast | E-RL | monotone Extra Trees on F1, residual over the last reading (arm RL); exploratory |
| Ridge-Base | Ridge-Base | Ridge, F0, extended alpha grid (Ridge-Base-ext) |
| Ridge-Eng | Ridge-Eng | Ridge, F1, extended alpha grid (Ridge-Eng-ext) |
| Persist-24h | Persist-24h | mean soil moisture of the past 24 h |
| Persist-Last | Persist-Last | last soil-moisture reading |

Purged results carry "(purged)" where the protocol is not otherwise clear.

## 2. Main model and its caveats

**Main model: ET-Eng-M-Res24**, chosen by the pre-registered rule P8-D24 on fresh seeds. **Main comparison model: ET-Eng-M.**

| | ET-Eng-M-Res24 | ET-Eng-M | Persist-24h |
|---|---|---|---|
| purged CV, seeds 42–46: MAE, mean of S1, S2, S4, S5 (% VWC) | 1.532 | 1.698 | 1.603 |
| purged CV, seeds 47–51 (confirmation): same | 1.543 | 1.729 | 1.603 |

Caveats, stated wherever ET-Eng-M-Res24 is presented:
1. It was **defined after the step 8.1 results** and then **confirmed on fresh seeds 47–51** under the pre-registered rule.
2. **Its margin over Persist-24h is small:** mean MAE 1.543 vs 1.603 on seeds 47–51. Under the
   "beats" rule (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs) it beats Persist-24h only in **S5** there
   (S2, S5 on seeds 42–46).
3. **Under grouped CV, ET-Eng-M is better in every sector** (lower MAE in 5 of 5 sectors, seeds 42–46).
4. **It has the lowest F1-macro of the three in S4** (ET-Eng-M-Res24 / ET-Eng-M / Persist-24h: 0.528 / 0.610 / 0.595 on seeds 42–46,
   0.541 / 0.607 / 0.596 on seeds 47–51). Part of the gap comes from a few rows predicted into a class that does not occur in
   the S4 target (Danger: 5 rows over five seeds); in each fold where this happens the class enters the macro average
   with F1 = 0 (`per_class_f1.md`, `confusion_purged.csv`).
5. **It is much more stable across seeds than ET-Eng-M in S1** (SD of the S1 MAE, ET-Eng-M-Res24 / ET-Eng-M: 0.043 / 0.210 on seeds
   42–46, 0.072 / 0.471 on seeds 47–51).

## 3. Key messages (with the P8-D26 qualifiers and the P8-D28 wording)

1. **Grouped CV is optimistic for these data; the purge raises every trained model's error.** MAE rise under the
   purge (mean of S1, S2, S4, S5): XGB-Base-M +68.5 %, XGB-Eng-M +103.4 %, ET-Eng-M
   +72.1 %, ENS (ET-Eng-M + XGB-Eng-M) +86.8 %; ET-Eng-M-Res24 +22.0 %, ET-Eng-M-ResLast +30.3 %. *Qualifier:* the purge also
   removes training rows (72.9 [62.5, 82.5] % kept, mean [min, max] over purged tasks), so part of every rise may come from less
   training data. The residual models lose the same share of training rows, but their error rises only
   22.0–30.3 %; this **suggests** that most of ET-Eng-M's 72.1 % rise comes from leakage rather
   than from less training data. This is an indication, not a proof.
2. **Engineered inputs and the choice of algorithm both matter.** Under the purge, ET-Eng-M has 27.8 %
   lower MAE than XGB-Base-M (feature effect, XGB-Eng-M vs XGB-Base-M: 12.1 %; algorithm
   effect, ET-Eng-M vs XGB-Eng-M: 17.9 %). Under grouped CV: 29.3 %,
   27.2 % and 3.0 %.
3. **Persistence of the 24-h mean is a strong baseline under the purge.** Models that beat Persist-24h in S1 or S4 under
   the purge, on either seed set: none. ET-Eng-M beats it in S2 (seeds 42–46) and S2 (seeds 47–51);
   ET-Eng-M-Res24 in S2, S5 (seeds 42–46) and S5 (seeds 47–51). *Qualifier:* for the step 8.1 models Persist-24h matches or beats the trees in S1, S4 and S5; the residual
   models (proposed after step 8.1) beat it in S5.
4. **The monotone constraint costs almost no accuracy and removes wrong-signed water responses.** Grouped CV only:
   no unconstrained model was run with the purge. MAE difference constrained − unconstrained: Extra Trees
   +0.0581 % VWC (per sector -0.0542 to +0.3276), XGBoost +0.0003 (-0.0263 to +0.0282). Unconstrained models lower the prediction when
   water is added in up to 53.8 % (ET-Eng), 52.0 % (XGB-Eng) and
   49.8 % (ET-Base) of test rows; constrained models in 0.0 %.
5. **Response to planned irrigation.** The monotone constraint guarantees the direction of the response to planned irrigation. Its magnitude is not reliably identified from these observational data: under the purged protocol the models predict much smaller rises than those observed after irrigation events, while under grouped CV some predicted rises are several times larger (R24, sector 1, +180 min: 7.25 vs 1.47 % VWC observed). Using the predicted magnitude to choose irrigation volumes would require dedicated validation, for example controlled irrigation experiments. The observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do not grow with volume, so they are a plausibility reference, not ground truth. *Qualifier:* the response is learned from observational data
   and not validated as causal. (Numbers: purged refits, S5 +60 min: ET-Eng-M-Res24 0.12, ET-Eng-M 0.29, observed 1.89 % VWC;
   in 23 of 24 compared cells with a positive observed effect the purged prediction is below the observed effect;
   flags predicted > 2 × observed: ET-Eng-M (grouped CV): 4; ET-Eng-M-Res24 (grouped CV): 1; ET-Eng-M-ResLast (grouped CV): 3; observed effect ≤ 0 in 5 of 17 compared bins.)
6. **Rare classes drive the F1-macro behaviour.** Under the purge, a class with no rows in a fold's training rows
   cannot be predicted from that fold: S4 Saturation: 5 folds, ET-Eng-M-Res24 F1 of the class 0.00 at most.

**Discussion point: cause of the wrong-signed water responses (P8-D31, P8-D32).** Unconstrained models, and Ridge,
which is not monotone, sometimes lower the prediction when water is added. One possible explanation is that
irrigation tends to be applied to dry soil, so that a naive model learns that more water means drier soil. A check
fixed in advance (P8-D31: soil moisture in the row before each irrigation event vs the rows without irrigation;
supported if it holds in at least 3 of 5 sectors) supported this in **1 of 5 sectors** (S3). The cause
of the wrong-signed responses therefore **remains open**.

## 4. Exploratory section: ET-Eng-M-ResLast

ET-Eng-M-ResLast (residual over the last reading) was proposed together with ET-Eng-M-Res24 after the step 8.1 results. It is
reported with its seeds 42–46 results (purged and grouped CV; `exploratory_res_last.md`) and was **not confirmed on
fresh seeds**. Purged mean MAE of S1, S2, S4, S5: 1.594.

## 5. Methods

- **Data:** the published preprocessed file of each sector (rows, period: `dataset_overview.md`). **Target:**
  `target_mean_24h`, the mean soil moisture (% VWC) of rows t … t+143 of the published file, row t included.
  **Classes** (F1-macro and accuracy, and stratification only): Danger, Stress, Optimal, Excess, Saturation from the
  sector thresholds PWP, MADP, FC, SP of the dataset documentation, left-closed intervals.
- **Models:** one model per sector; inputs F0 (base) and F1 (base + engineered past-data features); see
  `experimental_design.md`. Monotone constraint +1 on `water_vol_to_24h` (planned water in the next 24 h, the only
  input from after t). ET-Eng-M-Res24: the model learns y − o(t), o(t) = `sm_mean_24h`(t) (or `soil_moisture`(t) where
  missing); the prediction o(t) + tree output stays monotone in water because o(t) does not depend on water.
- **Search spaces** (`src/models/zoo.py`, `suggest`): Extra Trees n_estimators 100–500 (step 50), max_depth 3–16,
  min_samples_leaf 1–50 (log), max_features 0.3–1.0; XGBoost n_estimators 50–600 (step 25), max_depth 2–8,
  learning_rate 0.01–0.3 (log), subsample 0.5–1.0, colsample_bytree 0.5–1.0, min_child_weight 1–20 (log),
  reg_lambda 10⁻³–10 (log); Ridge alpha 10⁻³ … 10⁵ in half-decade steps (17 values). **30 Optuna TPE trials**
  on the mean inner MAE.
- **Cross-validation:** 5 outer folds of 3-day groups, stratified on the target class (StratifiedGroupKFold), 3
  inner folds; seeds 42–46, confirmation 47–51. **Purged CV:** 143 rows removed on each side of every test block from
  the outer and the inner training rows; sector 3 is not estimable under the purge.
- **Metrics:** MAE, RMSE, R², F1-macro (over the classes present in the true or predicted labels), accuracy,
  maximum absolute error, bias; per fold, then the mean over folds per seed, then the mean ± SD over seeds per
  sector; "mean of S1, S2, S4, S5" = unweighted mean of the four sectors. "Beats" = lower mean MAE and better in at
  least 20 of 25 seed–fold pairs.
- **Water response:** refits of recorded fold models from their recorded hyperparameters, used only if they
  reproduce their recorded test predictions exactly; +10, +30, +60, +120, +180 min × 1.1 L/min added to the planned
  water. Grouped-CV refits seed 42 and purged refits seed 47 on Kaggle; Ridge refits seed 42 on the laptop.
  **Observed response:** P8-D25 (events, bins, reference drift).
- **SHAP:** TreeExplainer on the refitted purged seed-42 fold models, up to 500 test rows per fold.
- **Software:** Python (laptop 3.11; Kaggle 3.13), numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, xgboost 3.2.0, optuna 5.1.0, shap 0.51.0, scipy 1.17.1 (`requirements.txt`; every Kaggle record stores its
  environment). Kaggle sessions: CPU, 4 cores.

## 6. Limitations

- Cross-validation estimates only; there is no held-out test period in this protocol.
- The purged numbers are the primary result; grouped CV is optimistic. Sector 3 is not estimable under the purge.
- Rare classes with no training rows in the folds that test them make F1-macro unstable in S3 and S4.
- With the clock-time target and a chronological split, the models were not distinguishable from persistence
  (`REPORT.md` §6).
- **Water response:** The monotone constraint guarantees the direction of the response to planned irrigation. Its magnitude is not reliably identified from these observational data: under the purged protocol the models predict much smaller rises than those observed after irrigation events, while under grouped CV some predicted rises are several times larger (R24, sector 1, +180 min: 7.25 vs 1.47 % VWC observed). Using the predicted magnitude to choose irrigation volumes would require dedicated validation, for example controlled irrigation experiments. The observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do not grow with volume, so they are a plausibility reference, not ground truth.
- The irrigation-decision layer is not built.
- F1-macro definition choices: macro over the classes present; fold mean, not pooled.
- One dataset, one season, one site.

## 7. Future work

- **Controlled irrigation experiments** to measure the soil-moisture response to irrigation volume directly, as the
  basis for any use of the predicted magnitude in irrigation decisions.
- A held-out later season; the irrigation-decision layer.

## 8. Evidence map

| id | quantity | value | source | selection |
|---|---|---|---|---|
| H-42-ET-Eng-M-Res24 | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46, ET-Eng-M-Res24 | 1.532 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M-Res24; sector = 1,2,4,5; metric = MAE |
| H-42-ET-Eng-M | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46, ET-Eng-M | 1.698 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE |
| H-42-Persist-24h | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46, Persist-24h | 1.603 | summary_all.csv | protocol = purged CV, seeds 42–46; model = Persist-24h; sector = 1,2,4,5; metric = MAE |
| H-47-ET-Eng-M-Res24 | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 47–51 (confirmation), ET-Eng-M-Res24 | 1.543 | summary_all.csv | protocol = purged CV, seeds 47–51 (confirmation); model = ET-Eng-M-Res24; sector = 1,2,4,5; metric = MAE |
| H-47-ET-Eng-M | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 47–51 (confirmation), ET-Eng-M | 1.729 | summary_all.csv | protocol = purged CV, seeds 47–51 (confirmation); model = ET-Eng-M; sector = 1,2,4,5; metric = MAE |
| H-47-Persist-24h | MAE, mean of sectors 1, 2, 4, 5, purged CV, seeds 47–51 (confirmation), Persist-24h | 1.603 | summary_all.csv | protocol = purged CV, seeds 47–51 (confirmation); model = Persist-24h; sector = 1,2,4,5; metric = MAE |
| M1-XGB-Base-M | MAE rise under the purge, XGB-Base-M (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 68.5 | summary_all.csv | protocol = purged CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE |
| M1-XGB-Eng-M | MAE rise under the purge, XGB-Eng-M (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 103.4 | summary_all.csv | protocol = purged CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE |
| M1-ET-Eng-M | MAE rise under the purge, ET-Eng-M (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 72.1 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE |
| M1-ENS (ET-Eng-M + XGB-Eng-M) | MAE rise under the purge, ENS (ET-Eng-M + XGB-Eng-M) (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 86.8 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ENS (ET-Eng-M + XGB-Eng-M); sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = ENS (ET-Eng-M + XGB-Eng-M); sector = 1,2,4,5; metric = MAE |
| M1-ET-Eng-M-Res24 | MAE rise under the purge, ET-Eng-M-Res24 (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 22.0 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M-Res24; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = ET-Eng-M-Res24; sector = 1,2,4,5; metric = MAE |
| M1-ET-Eng-M-ResLast | MAE rise under the purge, ET-Eng-M-ResLast (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1 | 30.3 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M-ResLast; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = ET-Eng-M-ResLast; sector = 1,2,4,5; metric = MAE |
| M1-kept | share of the outer training rows kept after the purge (%), mean [min, max] over tasks | 72.9 [62.5, 82.5] | reports/tables/phase8_81b_messages.csv | message 1, quantity 'purged runs: share …' |
| M2-total-pg | MAE reduction ET-Eng-M vs XGB-Base-M (%), mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46 | 27.8 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = purged CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE |
| M2-total-gr | MAE reduction ET-Eng-M vs XGB-Base-M (%), mean of sectors 1, 2, 4, 5, grouped CV, seeds 42–46 | 29.3 | summary_all.csv | protocol = grouped CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE |
| M2-feature-pg | MAE reduction XGB-Eng-M vs XGB-Base-M (%), mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46 | 12.1 | summary_all.csv | protocol = purged CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = purged CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE |
| M2-feature-gr | MAE reduction XGB-Eng-M vs XGB-Base-M (%), mean of sectors 1, 2, 4, 5, grouped CV, seeds 42–46 | 27.2 | summary_all.csv | protocol = grouped CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = XGB-Base-M; sector = 1,2,4,5; metric = MAE |
| M2-algorithm-pg | MAE reduction ET-Eng-M vs XGB-Eng-M (%), mean of sectors 1, 2, 4, 5, purged CV, seeds 42–46 | 17.9 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = purged CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE |
| M2-algorithm-gr | MAE reduction ET-Eng-M vs XGB-Eng-M (%), mean of sectors 1, 2, 4, 5, grouped CV, seeds 42–46 | 3.0 | summary_all.csv | protocol = grouped CV, seeds 42–46; model = ET-Eng-M; sector = 1,2,4,5; metric = MAE vs protocol = grouped CV, seeds 42–46; model = XGB-Eng-M; sector = 1,2,4,5; metric = MAE |
| M3-res24-47 | sectors where ET-Eng-M-Res24 beats Persist-24h, purged CV, seeds 47–51 (confirmation) | S5 | baselines_beats.csv | protocol = purged CV, seeds 47–51 (confirmation); model = ET-Eng-M-Res24; baseline = Persist-24h; beats = True |
| M3-res24-42 | sectors where ET-Eng-M-Res24 beats Persist-24h, purged CV, seeds 42–46 | S2, S5 | baselines_beats.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M-Res24; baseline = Persist-24h; beats = True |
| M3-etm-42 | sectors where ET-Eng-M beats Persist-24h, purged CV, seeds 42–46 | S2 | baselines_beats.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M; baseline = Persist-24h; beats = True |
| M3-etm-47 | sectors where ET-Eng-M beats Persist-24h, purged CV, seeds 47–51 (confirmation) | S2 | baselines_beats.csv | protocol = purged CV, seeds 47–51 (confirmation); model = ET-Eng-M; baseline = Persist-24h; beats = True |
| M3-s1s4 | models that beat Persist-24h in S1 or S4 under the purge (seeds 42–46 and 47–51) | none | baselines_beats.csv | protocol in purged; baseline = Persist-24h; sector in 1, 4; beats = True |
| M4-constraint effect, ET | constraint effect, ET (grouped CV): MAE difference, mean over sectors (% VWC) | +0.0581 | ablation_effects.csv | protocol = grouped CV, seeds 42–46; effect = constraint effect, ET…; metric = MAE |
| M4-constraint effect, ET-range | constraint effect, ET (grouped CV): per-sector range (% VWC) | -0.0542 to +0.3276 | ablation_effects.csv | protocol = grouped CV, seeds 42–46; effect = constraint effect, ET…; metric = MAE |
| M4-constraint effect, XGB | constraint effect, XGB (grouped CV): MAE difference, mean over sectors (% VWC) | +0.0003 | ablation_effects.csv | protocol = grouped CV, seeds 42–46; effect = constraint effect, XGB…; metric = MAE |
| M4-constraint effect, XGB-range | constraint effect, XGB (grouped CV): per-sector range (% VWC) | -0.0263 to +0.0282 | ablation_effects.csv | protocol = grouped CV, seeds 42–46; effect = constraint effect, XGB…; metric = MAE |
| M4-neg-ET-Eng | largest share of test rows with a negative water response, ET-Eng (%) | 53.8 | water_response.csv | protocol = grouped CV; model = ET-Eng; max over sector × amount |
| M4-neg-XGB-Eng | largest share of test rows with a negative water response, XGB-Eng (%) | 52.0 | water_response.csv | protocol = grouped CV; model = XGB-Eng; max over sector × amount |
| M4-neg-ET-Base | largest share of test rows with a negative water response, ET-Base (%) | 49.8 | water_response.csv | protocol = grouped CV; model = ET-Base; max over sector × amount |
| M4-neg-mono | largest share of negative water responses over every constrained model and cell (%) | 0.0 | water_response.csv | constrained models, both protocols |
| M5-res24-gr-s1-180 | ET-Eng-M-Res24 grouped CV (seed 42), S1, +180 min: median predicted rise (% VWC) | 7.25 | water_response_vs_observed.csv | config = E-res; sector = 1; minutes = 180 |
| M5-obs-s1-180 | observed effect, S1, bin (165, 231] L (+180 min) (% VWC) | 1.47 | observed_irrigation_bins.csv | sector = 1; compared with = 180 |
| M5-res24-pg-s5-60 | ET-Eng-M-Res24 purged (seed 47), S5, +60 min: median predicted rise | 0.12 | water_response_vs_observed.csv | config = E-res-pg; sector = 5; minutes = 60 |
| M5-etm-pg-s5-60 | ET-Eng-M purged (seed 47), S5, +60 min: median predicted rise | 0.29 | water_response_vs_observed.csv | config = E-pg; sector = 5; minutes = 60 |
| M5-obs-s5-60 | observed effect, S5, bin (49.5, 99] L (+60 min) | 1.89 | observed_irrigation_bins.csv | sector = 5; compared with = 60 |
| M5-pg-below | purged refits: compared cells with a positive observed effect in which the predicted rise is below the observed effect | 23 of 24 | water_response_vs_observed.csv | config in E-res-pg, E-pg; observed effect > 0 |
| M5-flags | cells with predicted > 2 × observed, by model (P8-D25 flags) | ET-Eng-M (grouped CV): 4; ET-Eng-M-Res24 (grouped CV): 1; ET-Eng-M-ResLast (grouped CV): 3 | water_response_vs_observed.csv | flag (all rows) = predicted > 2 × observed |
| M5-notpos | compared bins (S1, S2, S4, S5) with an observed effect ≤ 0 | 5 of 17 | observed_irrigation_bins.csv | compared = True; sector in 1, 2, 4, 5 |
| M6-rare | test folds (sector, seed, fold) whose class has no rows in the purged training rows | S4 Saturation: 5 folds, ET-Eng-M-Res24 F1 of the class 0.00 at most | rare_class_training_rows.csv | class rows in purged training rows = 0 |
| C-grouped | sectors in which ET-Eng-M has a lower grouped-CV MAE than ET-Eng-M-Res24 (seeds 42–46) | 5 of 5 | summary_all.csv | protocol = grouped CV, seeds 42–46; sectors 1–5; metric = MAE |
| C-f1s4-42 | F1-macro in S4, purged CV, seeds 42–46: ET-Eng-M-Res24 / ET-Eng-M / Persist-24h | 0.528 / 0.610 / 0.595 | summary_all.csv | protocol = purged CV, seeds 42–46; sector = 4; metric = F1_macro |
| C-f1s4-47 | F1-macro in S4, purged CV, seeds 47–51 (confirmation): ET-Eng-M-Res24 / ET-Eng-M / Persist-24h | 0.541 / 0.607 / 0.596 | summary_all.csv | protocol = purged CV, seeds 47–51 (confirmation); sector = 4; metric = F1_macro |
| C-f1s4-absent | S4, purged seeds 42–46: rows ET-Eng-M-Res24 predicts into classes absent from the S4 target (over 5 seeds) | Danger: 5 | confusion_purged.csv | model = ET-Eng-M-Res24; sector = 4; pred = a class with no true rows |
| C-sd-s1-42 | SD over seeds of the S1 MAE, purged CV, seeds 42–46: ET-Eng-M-Res24 / ET-Eng-M | 0.043 / 0.210 | summary_all.csv | protocol = purged CV, seeds 42–46; sector = 1; metric = MAE; column sd |
| C-sd-s1-47 | SD over seeds of the S1 MAE, purged CV, seeds 47–51 (confirmation): ET-Eng-M-Res24 / ET-Eng-M | 0.072 / 0.471 | summary_all.csv | protocol = purged CV, seeds 47–51 (confirmation); sector = 1; metric = MAE; column sd |
| D-timing | sectors in which irrigation events start at lower soil moisture than the rows without irrigation (pre-registered check P8-D31, primary measure) | 1 of 5 | reports/tables/phase8_82_irrigation_timing.csv | measure = primary; column 'sector supports (primary)' |
| D-timing-sectors | sector(s) where the P8-D31 check holds | S3 | reports/tables/phase8_82_irrigation_timing.csv | measure = primary; sector supports = True |
| X-resl | MAE, purged CV, seeds 42–46, ET-Eng-M-ResLast | 1.594 | summary_all.csv | protocol = purged CV, seeds 42–46; model = ET-Eng-M-ResLast; sector = 1,2,4,5; metric = MAE |

All sources are in `reports/paper/phase8/` unless a path is given.
