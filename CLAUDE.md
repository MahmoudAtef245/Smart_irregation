# TASK: Beat the Adamo et al. (2026) soil-moisture prediction model (AquaGuard Egypt, FarmGuard-IS)

## 0. Context
I am the ML member responsible for Smart Irrigation (FarmGuard-IS) in AquaGuard Egypt, a final-year Computer & Communications Engineering graduation project. My supervisor's rule: first reproduce the published paper's results on its own dataset, then improve on them. A senior ML reviewer checks your work at every checkpoint and sends further instructions, so write everything so it can be reviewed without re-running it.

This folder contains:
- The paper: Adamo, Colizzi, Dimauro, Guerriero, Lomonte, "Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions", Smart Agricultural Technology 15 (2026) 102558. File: <PAPER_FILE.pdf>
- The paper's dataset. File(s): <DATASET_FILES>
If a name above is still a placeholder, find the files yourself and tell me which ones you used.

GOAL: build a model that predicts the same target as Adamo's ML model more accurately, under a fair comparison, chosen by comparing several algorithms; then document the winner with every metric and figure the paper reports, plus the standard ones a thesis committee expects.

Background: in the paper, each sector has an ML model that approximates the soil-moisture response during irrigation, and that model is embedded as linear constraints in a MILP that allocates water across sectors. Their model choice may therefore be limited to MILP-embeddable models. Confirm this from the paper; do not assume it.

## 1. Standing rules
Save this whole prompt as CLAUDE.md in the folder root before anything else, so these rules apply in every session.
1. Never edit, move or overwrite the original dataset or the paper. Write derived data to data/interim/ and data/processed/.
2. The test set is locked. Split once, save the split (indices or cut dates) to data/splits/, and evaluate candidates on the test set only in Phase 3. The single exception is one test evaluation of the reproduced Adamo model in Phase 1, because that model is fixed by the paper and not tuned. Append every test evaluation to reports/test_log.csv (timestamp, model, config, metrics). Model selection uses validation / cross-validation only.
3. No leakage. Chronological split, no shuffling of time-ordered rows. Fit scalers, imputers and encoders on the training data only. Lag and rolling features use past values only. Every input must be known at the moment the prediction is made: no measurement taken after the irrigation decision may be an input. If samples can straddle a split boundary, leave a gap at least as long as the prediction horizon.
4. Fair comparison. Every model uses the same target, the same split, the same tuning budget and the same metric code. A model that uses extra inputs is reported as a separate, labelled row.
5. Reproducible. Every run reads a YAML config from configs/, sets all seeds (Python, NumPy, and the framework), and appends one row to reports/results.csv: run_id, timestamp, git commit, config file, model, variant, feature set, split, every metric. Initialise git if needed; commit at every checkpoint.
6. Every number in a report comes from results.csv or test_log.csv. Numbers taken from the paper are quoted with page and table/figure number. Never invent or estimate a number. If the paper does not state something, write "not stated in the paper".
7. When the paper is ambiguous, take the option most faithful to it, record it in reports/ASSUMPTIONS.md (what, why, the alternative) and continue. Record design choices in reports/DECISIONS.md.
8. Stack: Python 3.10+, numpy, pandas, scikit-learn, scipy, matplotlib, seaborn, optuna, shap, joblib, pyyaml, xgboost, lightgbm. Ask me before adding anything else, including TensorFlow or PyTorch. Use a virtual environment (.venv) and a requirements.txt with pinned versions. Use pathlib so everything runs on Windows.
9. Everything must run on a laptop CPU. Warn me before any run expected to take more than 30 minutes.
10. Code lives in src/ with type hints, docstrings and a command-line entry point per script; no hard-coded paths or magic numbers (they go in configs/). Notebooks are for exploration only; reported numbers come from scripts. README.md lists the one command that runs each phase.
11. Honesty first. If no model beats Adamo under fair conditions, say so plainly and report the best attempt. Never tune on the test set, drop inconvenient sectors or seeds, or change the metric after seeing results. If a result looks too good, suspect leakage and check before reporting it.
12. Checkpoints. At the end of each phase, update reports/REVIEW_PACKET.md, print "CHECKPOINT <n> READY", and stop until I say continue.
13. Reviewer decisions R-01 … R-41 (reports/DECISIONS.md) are binding. In particular: the only input allowed to come from after t is the planned water for the next 24 h (the decision variable; from R-24 it may be split by time window or by hour); every other Track M input must be known at time ≤ t (R-09).

## 2. Folder layout
configs/ · data/interim/ · data/processed/ · data/splits/ · src/data/ · src/features/ · src/models/ · src/evaluation/ · src/viz/ · models/ · reports/figures/ · reports/tables/ · notebooks/ · tests/
Add pytest tests for the split (no time overlap between train/validation/test) and for the feature functions (no future values used).

## 3. Phases

### Phase 0: read the paper and audit the data → CHECKPOINT 0
a) Read the whole paper: methods, dataset, experiments, every table and figure, and any appendix. Write reports/PAPER_SPEC.md containing:
   - The prediction task: exact target variable and unit; every input; time step; horizon; one model per sector or one global model; how a training sample is built (for example one sample per irrigation event).
   - The ML algorithm(s) Adamo used, their hyperparameters, and the stated reason for the choice.
   - Preprocessing and filtering steps.
   - The train / validation / test protocol: split method, sizes, dates, cross-validation.
   - Every reported result as a table: metric | value | scope (sector / overall) | source (page, table or figure). Keep prediction-level results (RMSE, MAE, R², …) separate from decision-level results (water use, % of sectors in the optimal moisture range, solver time).
   - An inventory of every figure and table: number, what it shows, its axes, and whether it concerns the prediction model.
   - The baselines and how each is defined.
   - Open questions: everything we need that the paper does not state.
b) Audit the dataset and write reports/DATA_AUDIT.md: files, columns, dtypes, units, time range, sampling interval, number of sectors, rows per sector, number of irrigation events, missing values, duplicate timestamps, gaps, outliers and physically impossible values. Include a table mapping each paper variable to a dataset column (or "missing"), and say whether the data matches the paper's description (size, dates, sectors). Save 3 to 5 overview plots as reports/figures/00_*.png (series per sector, missingness, distributions).
c) For each input, mark whether the AquaGuard field node can supply it: yes / no / unknown. The node measures soil moisture at 10, 30 and 60 cm, soil temperature, air temperature and humidity, rainfall and solar radiation; it receives weather forecasts; valve open time and water volume are known from the controller.
Train nothing in Phase 0.

### Phase 1: reproduce Adamo → CHECKPOINT 1
- Implement Adamo's model exactly as the paper describes (inputs, target, per-sector setup, hyperparameters, protocol). Where the paper is silent, follow ASSUMPTIONS.md.
- Implement a naive baseline as the floor (persistence / no change, or the per-sector mean; pick the one that fits the target).
- Lock the split. If the paper defines one, use it. Otherwise use a chronological 70 / 15 / 15 split per sector with the same cut dates for all sectors. Save it.
  - **[Replaced by reviewer decision R-03, 2026-12-07]** Track M split = option C: each sector is cut chronologically 70/15/15 within its own irrigation season (up to its last validated event + 24 h), with a 24-h clock gap at each cut. Validation and test must each contain ≥ 3 irrigation events per sector; if not, move that sector's cuts (e.g. 60/20/20) and record it; if still impossible, stop and report, never drop the sector. The post-season dry-down tail is a second, "out-of-season" test set, reported separately and never used for selection. Pooled models exclude from training every row, from any sector, whose timestamp falls inside any sector's validation or test window ± 24 h.
- If the paper's protocol is not chronological (for example random k-fold over time-series samples), run Adamo's model under the paper's protocol (to compare with the published numbers) and also under our chronological split. Every later comparison is reported under both, and the "better than Adamo" claim must hold under both.
  - **[Replaced by reviewer decision R-01, 2026-12-07]** Two tracks. Track R = the published files exactly as they are + the paper's CV, used only to reproduce Table 3. Track M = the corrected data (true clock-time 24-h target, fault rule, Sector-5 flow rate 0.4 L/min, pH/EC error codes set to missing) + the option-C split. All model comparisons and the "better than Adamo" verdict use **Track M only**; Track R results are reported but never used for the verdict.
- Write reports/tables/phase1_reproduction.md: metric | paper value | our reproduction | difference %.
- If the reproduction differs from the paper by more than 10% (relative) on the main metric, stop and list the likely causes instead of moving on.

### Phase 2: compare algorithms → CHECKPOINT 2
Before training, write in DECISIONS.md: the primary metric (the paper's main prediction metric; RMSE if it has none), the secondary metrics, and the selection rule.
Candidates, all on the same target and split:
 1. Naive baseline
 2. Adamo's model (reproduced)
 3. Linear, Ridge, Lasso
 4. Polynomial ridge (degree 2)
 5. Decision tree
 6. Random Forest, Extra Trees
 7. Gradient boosting: HistGradientBoosting, XGBoost, LightGBM
 8. SVR (RBF kernel)
 9. k-nearest neighbours
 10. MLP with ReLU activations
 11. Sequence models (LSTM / GRU / 1D-CNN) only if the data is truly sequential with enough samples; ask me first, since this adds TensorFlow.
  - **[Decided by reviewer, R-16, 2026-12-07]** No sequence models and no TensorFlow (small, gappy in-season training sets). Listed as future work on live AquaGuard data.
  - **[Added by reviewer, R-19, R-21]** Every algorithm also gets a Δ-target variant (predict y(t+24 h) − y(t), return y(t) + Δ̂). Add the hybrid ŷ = y(t) + a·W + g(other inputs), with a ≥ 0 taken from the R-20 event estimate on the training period. Add monotone-constrained XGBoost, LightGBM and HistGradientBoosting (R-09).
Variants, each reported as its own labelled row:
 - A: one model per sector (as in the paper) vs B: one pooled model with sector as a feature.
 - Feature sets: F0 = the paper's inputs exactly; F1 = F0 + engineered features from past data only (lags, rolling means, moisture rate of change, time of day, day of year, recent water applied, …); F2 = only inputs the AquaGuard node can supply (deployable).
Tuning: Optuna (or grid search) inside TimeSeriesSplit on the training split only, with the same budget for every model (50 trials or 10 minutes per model, whichever comes first) and a fixed seed. Score on the validation split; for stochastic models report mean ± std over 5 seeds.
  - **[Replaced by reviewer decisions R-14, R-15, R-17, 2026-12-07]**
    - Inner CV: 3 time-series folds with a 24-h gap, on the training split only.
    - Staged budget, the same for every model within a stage:
      - Stage A (screen): every algorithm × {level, Δ} target × F0, per sector, 20 Optuna trials each, plus the hybrid.
      - Stage B: the top 4 Stage-A configurations on F1, F2, F2+EC and the pooled variant, 50 trials each.
      - Give a time estimate before each stage.
    - Low-data rule: a sector whose training data covers fewer than 7 distinct calendar days is not tuned. It uses conservative fixed hyperparameters, written in the config before the run. It stays in every table but is left out of the selection score, and the report says so.
    - The dry-down rows are out of training, tuning and selection everywhere.
  - **[Selection rule, R-13]** Per sector, skill = 1 − MAE_model / MAE_persistence on validation. Selection score = the unweighted mean of the per-sector skills. Tie-break: the number of sectors with skill > 0. Eligible only if mean skill > 0. Also report the unweighted mean MAE.
  - **[Water check, R-20]** Each Stage-B finalist gets a column "water response: model slope / event estimate". The event estimate is the per-litre moisture rise after irrigation events, measured from the data. A finalist whose response is flat or negative is flagged "not usable for irrigation decisions".
  - **[Pooled models, R-12]** Exclude every sector's validation and test windows (± 24 h) from pooled training. Pooled dry-down results are labelled "not leak-free" and never used for a claim.
Write reports/tables/phase2_comparison.md and .csv: model | variant | feature set | validation primary metric (mean ± std) | secondary metrics | fit time | inference time per sample | MILP-embeddable (yes/no and how: linear models, trees, tree ensembles and ReLU networks can be encoded; RBF-SVR, kNN and LSTM cannot) | deployable on AquaGuard inputs (yes/no).
Figures: bar chart of the validation primary metric with error bars; heatmap of error by model × sector.
Select three models: the overall winner (best validation primary metric), the best MILP-embeddable model, and the best deployable-only (F2) model. Write the reasoning in DECISIONS.md. Do not touch the test set; wait for review.
  - **[Added by reviewer, R-24, 2026-12-07]** One bounded Stage C after Checkpoint 2, fully specified in DECISIONS.md before any run (Stage A-type runs 20 trials, Stage B-type 50; every result reported; nothing else changes on validation afterwards): C1 water-timing inputs (planned water in 0–12 h and 12–24 h), C2 hybrid v2 (measured response curve, a ≥ 0 fitted in the training CV), C3 MLP with standardised target (the earlier MLP run is logged as a fixed bug), C4 XGBoost-Δ on F1. **Replacement rule:** a Stage C model replaces a current selection only if its selection score is higher by at least 0.01.
  - **[Added by reviewer, R-25]** Fourth selection: the **best decision-usable model** = highest selection score among models that pass the water check. Water inputs must have a positive PDP slope at every lag where the measured response is significantly above zero; sectors / lags with no detectable effect are "cannot be checked", not "pass". If no decision-usable model has skill > 0, the most accurate one still goes to Phase 3, labelled so.
  - **[Added by reviewer, R-28]** CHECKPOINT 2.5 after Stage C: list the Phase 3 models (overall winner, best MILP-embeddable, best deployable, best decision-usable, persistence, best Adamo version) and stop before the test set.

### Phase 3: final evaluation of the winner → CHECKPOINT 3
- Retrain the three selected models on train + validation with the chosen hyperparameters and evaluate each once on the test set (logged), next to Adamo's reproduced model and the naive baseline.
  - **[Replaced by reviewer decision R-28, 2026-12-07]** Evaluate every model on the Checkpoint-2.5 list once on the in-season test set and once on the dry-down test set. The Adamo reproduction reuses its Phase 1 test numbers. The test guard is extended to allow exactly one Phase 3 run.
  - **[Added by reviewer, R-30 … R-32, 2026-12-07]** The Phase 3 list is frozen (phase2_phase3_list.md) plus hybrid v2, "reported, no role" (R-31); roles cannot change after the test. One run (phase_tag `phase3`): retrain on train + validation with frozen hyperparameters and the 24-h gap, save every test prediction to data/processed/phase3_test_predictions.csv, and compute every metric, CI, test and figure afterwards from that file without re-predicting. Borderline water-check cases are shown as "borderline".
  - **[Added by reviewer, R-33]** REPORT.md sections: 1 Purpose · 2 Data · 3 Reproduction of Adamo (approximate) · 4 Audit of the published setup (ladder, R-26) · 5 Methods (with the commit hash that fixed each pre-set rule) · 6 Results (validation, then test; R-29 verdict) · 7 Water response · 8 Error analysis · 9 Limitations · 10 Implications for AquaGuard and next steps. Model cards state the water-check status per sector; DEFENSE_NOTES.md includes the five questions listed in R-33.
  - **[Added by reviewer, R-34]** data/processed is committed; check the dataset licence before pushing to any public remote.
  - **[Added by reviewer, R-35 … R-41, Checkpoint 3 review]** Comparison closed; reporting fixes only (no retraining, no new test evaluation). Verdict wording fixed by R-37; pooled-row weighting is a labelled sensitivity analysis (R-38); post-refit water check on train + validation rows and the "implausible" flag (R-39); KPI row RMSE < 3 % VWC (R-40); data/README.md attribution, tag `v1.0-adamo-comparison`, **push nothing until the user writes "push approved"**, no new modelling phase without approval (R-41).
- Metrics, overall and per sector: every prediction metric the paper reports, plus RMSE, MAE, R², MAPE (skip if values are near zero), maximum absolute error and bias (mean error); per horizon step if the forecast is multi-step.
- The "better than Adamo" verdict requires all of:
  (1) lower primary error than the reproduced Adamo model on the same test data;
      **[Replaced by reviewer decision R-18, 2026-12-07]** The winner must have lower Track M test MAE than persistence AND than the best version of Adamo. Best Adamo = the better, on validation, of (a) the reproduction with assumed hyperparameters and (b) XGBoost on F0 tuned with the Stage-A budget. Conditions (2) to (4) apply to both comparisons. The dry-down test is evaluated once in Phase 3, as a robustness test, for the final models, persistence and Adamo (R-15).
  (2) a significant difference: moving-block bootstrap 95% confidence interval of the per-sample error difference excludes zero, plus a Wilcoxon signed-rank test on per-sector errors;
  (3) a comparison with the paper's reported value (marked "indicative" if the protocols differ);
  (4) the number of sectors in which the winner beats Adamo.
  State the verdict in one plain sentence.
  **[Replaced by reviewer decision R-29, 2026-12-07]** The verdict is two sentences, each with the moving-block bootstrap 95 % CI of the MAE difference, a Wilcoxon signed-rank test on per-sector errors and the number of sectors won: (a) winner vs best Adamo; (b) winner vs persistence. If (b) is not significant, write "not distinguishable from persistence".
- Figures in reports/figures/ as PNG (300 dpi) and PDF, with units on every axis, readable fonts, colour-blind-safe colours and one consistent style:
  a) For every paper figure that concerns the prediction model, make the equivalent for our winner, with Adamo's reproduced model alongside. Map them in reports/FIGURE_MAP.md: paper Fig. n → our file.
  b) Also: predicted vs actual scatter with the y = x line (one panel per sector); actual vs winner vs Adamo time-series overlay on the test period, per sector; residual histogram; residuals vs predicted; error per sector; error vs horizon (if multi-step); permutation importance and a SHAP summary (tree models); learning curve (error vs training-set size); final model-comparison bar chart with error bars.
- Save each selected model in models/<name>-v1.0/: model file, fitted preprocessor/scaler, feature list, config, and model_card.md (name, version, intended use, out-of-scope use, training data, evaluation data, metrics, limitations, date).
- Write reports/REPORT.md as a thesis chapter: 1 Purpose · 2 Data (source, size, date range, sectors, preprocessing) · 3 Reproduction of Adamo · 4 Methods (candidates, features, tuning) · 5 Results (comparison table, test table vs the paper, figures) · 6 Error analysis (where and why it fails) · 7 Limitations (for example greenhouse data versus open fields in Egypt, a single dataset) · 8 Next steps toward deployment.
- Write reports/DEFENSE_NOTES.md in plain English for a final-year student: why each choice was made, and 10 likely committee questions with short model answers.

## 4. REVIEW_PACKET.md (update at every checkpoint)
Phase · what you did (bullets) · exact commands to reproduce · key tables (copied from reports/tables/) · new figures · deviations from the paper and new assumptions since the last checkpoint · anything that looks too good or suspicious · open questions for the reviewer · what you plan next.

## 5. Start now
Save this prompt as CLAUDE.md, set up .venv and requirements.txt, then show me a 5 to 8 line plan for Phase 0 and carry it out. Stop at CHECKPOINT 0.

---
## Appendix: resolved file names (added by Claude, session 1, 2026-12-07)
- Paper: `p2irre.pdf` (folder root).
- Dataset: folder `Soil Moisture, Irrigation Actuator and Weather Dat/` (raw data in `01_raw_data/`, dataset authors' processed data in `02_processed_data/`, their scripts in `03_code/`, plus `README.md` and `DATA_DICTIONARY.md`). Read-only.
