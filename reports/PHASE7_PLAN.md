# Phase 7 plan: follow-up experiments on Table 3 (pre-registration)

Status: **Phase 0 (audit and plan), approved 2026-12-12 with the answers recorded in `reports/PHASE7_DECISIONS.md` (P7-D01 … P7-D09).** The addendum (§10) was added at the start of step 7.1, before any run. One sentence of §1 was corrected (wording, P7-D08); the correction is marked in place.
Written 2026-12-12 on branch `phase7-followup`.

## 0. Starting point and naming

| Item | Value |
|---|---|
| Start commit (this task) | `8935afb6c963ac4994a6980916e1ebb0a1fe5261` (master, clean) |
| Branch | `phase7-followup` |
| Existing tests at start | `.venv\Scripts\python.exe -m pytest tests -q` → **33 passed** in 9.6 s |
| Local environment | Python 3.11.7, numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, xgboost 3.2.0, optuna 5.1.0 (`requirements.txt`) |

**Phase number = 7, not 5.** "Phase 5" is already used: commits `95bacd3` and `055bb89` ("Phase 5 P-00", "Phase 5: P-02 … P-04"), README rows "5: paper evidence" and "5: purge check", and tables `reports/tables/p5_*`. "Phase 6" is P-09 (README row "6: supervisor documents", REVIEW_PACKET "Checkpoint 6"). The next free number is **7**. Every name in your task that says `phase5` becomes `phase7` below. Inside this follow-up, "Phase 0 … Phase 5" still mean the steps of your task. To avoid a clash I call them **steps 7.0 … 7.5**.

---

## 1. Audit answers (evidence)

### Q1. Was XGBoost with F0 + F1 among the 66 screened configurations?

**Yes, three times. One of them also went through the full 5-seed, 30-trial L0 finals.**

- `reports/tables/phase4_screen_rank.csv`:
  - row 5: `xgb, level, F1`, screen rank **4**;
  - row 9: `xgb_mono, level, F1`, rank 8;
  - row 14: `xgb, delta, F1`, rank 13;
  - row 15: `xgb_mono, delta, F1`, rank 14.
  - For F0: row 21 `xgb, level, F0` (rank 20), row 33 `xgb_mono, level, F0` (rank 32).
  - ET on F0: row 17 `et, level, F0`, rank 16.
- `reports/tables/phase4_finalists.csv` row 5 and `reports/tables/phase4_final_rank.csv` row 3: **`xgb, level, F1` (no monotone constraint) is an L0 finalist**, final rank 2, mean sector MAE 1.530. Its 125 L0 tasks are in `data/interim/phase4/L0/tasks.jsonl`.
- `reports/tables/phase4_4a_xgb_decomposition.csv` already splits XGB (seed 42, screen) into a tuning effect and an F1-features effect: the F1 features lower the mean sector MAE by 0.525. This is the "feature effect" for XGB on one seed, without the monotone constraint.

So the configuration for your experiment B (**monotone** XGBoost on F0 + F1) was **screened only**: seed 42, 10 trials, 120-s cap. It was never run with 5 seeds and 30 trials. Experiment A (monotone XGBoost, F0) and experiment C (ET, F0) were also screened only.

**Seed-42 metrics per sector.** The values are the mean of the 5 outer-fold scores. They come from `data/interim/phase4/screen/tasks.jsonl` (10 trials), `data/interim/phase4/rescreen/tasks.jsonl` (ET-level-F1, R-50) and `data/interim/phase4/L0/tasks.jsonl` (30 trials). Each value was computed for this audit by grouping those records; nothing was re-run.

| Sector | Configuration (source) | F1-macro | Acc | MAE | R² | RMSE |
|---|---|---|---|---|---|---|
| S1 | ET-level-F1 (L0, 30 trials) | 0.963 | 0.965 | 0.717 | 0.982 | 1.682 |
| S1 | ET-level-F1 (re-screen, 10 trials) | 0.966 | 0.968 | 0.638 | 0.991 | 1.355 |
| S1 | XGB-level-F1 (L0, 30 trials) | 0.964 | 0.967 | 0.738 | 0.990 | 1.406 |
| S1 | XGB-level-F1 (screen, 10 trials) | 0.922 | 0.938 | 0.737 | 0.991 | 1.371 |
| S1 | **XGB-mono-level-F1** (screen, 10 trials) | 0.959 | 0.964 | 0.714 | 0.991 | 1.377 |
| S2 | ET-level-F1 (L0) | 0.882 | 0.950 | 0.518 | 0.983 | 1.332 |
| S2 | ET-level-F1 (re-screen) | 0.881 | 0.951 | 0.516 | 0.983 | 1.306 |
| S2 | XGB-level-F1 (L0) | 0.897 | 0.957 | 0.546 | 0.980 | 1.427 |
| S2 | XGB-level-F1 (screen) | 0.924 | 0.969 | 0.545 | 0.982 | 1.384 |
| S2 | **XGB-mono-level-F1** (screen) | 0.960 | 0.980 | 0.485 | 0.990 | 1.140 |
| S3 | ET-level-F1 (L0) | 0.760 | 0.864 | 2.470 | 0.903 | 3.132 |
| S3 | ET-level-F1 (re-screen) | 0.764 | 0.870 | 2.464 | 0.903 | 3.138 |
| S3 | XGB-level-F1 (L0) | 0.700 | 0.815 | 3.143 | 0.831 | 4.075 |
| S3 | XGB-level-F1 (screen) | 0.703 | 0.819 | 3.299 | 0.825 | 4.174 |
| S3 | **XGB-mono-level-F1** (screen) | 0.691 | 0.798 | 3.565 | 0.798 | 4.538 |
| S4 | ET-level-F1 (L0) | 0.816 | 0.909 | 1.254 | 0.947 | 2.236 |
| S4 | ET-level-F1 (re-screen) | 0.816 | 0.911 | 1.260 | 0.946 | 2.262 |
| S4 | XGB-level-F1 (L0) | 0.755 | 0.871 | 1.223 | 0.954 | 2.100 |
| S4 | XGB-level-F1 (screen) | 0.805 | 0.891 | 1.279 | 0.951 | 2.164 |
| S4 | **XGB-mono-level-F1** (screen) | 0.806 | 0.897 | 1.257 | 0.952 | 2.107 |
| S5 | ET-level-F1 (L0) | 0.979 | 0.977 | 1.172 | 0.992 | 2.089 |
| S5 | ET-level-F1 (re-screen) | 0.978 | 0.977 | 1.187 | 0.992 | 2.099 |
| S5 | XGB-level-F1 (L0) | 0.976 | 0.973 | 1.591 | 0.985 | 2.912 |
| S5 | XGB-level-F1 (screen) | 0.973 | 0.971 | 1.542 | 0.986 | 2.777 |
| S5 | **XGB-mono-level-F1** (screen) | 0.970 | 0.967 | 1.599 | 0.985 | 2.885 |

Notes for reading this table (descriptive only, nothing is decided from it):
- These are single-seed values. Table 3 is compared with the 5-seed mean, and the gap between the 10-trial screen and the 30-trial L0 is of the same order as many of the differences here (XGB-level-F1, S2 F1-macro: 0.924 at screen vs 0.897 at L0).
- *(Corrected at step 7.1, P7-D08.)* In S2, seed 42, XGB-mono-level-F1 (screen) is above the paper on accuracy (0.980 vs 0.96); so is XGB-level-F1 (screen, 0.969). Its R² (0.990 vs 0.99) is **equal at 2 d.p.**, not above. It is below the paper on F1-macro (0.960 vs 0.97). These are single-seed screen values; step 7.2 (experiment B, 5 seeds) tests whether anything holds. *(The first version said "the only seed-42 result … above the paper on S2 accuracy and R²"; both parts were wrong.)*

For reference, the 5-seed L0 means (mean ± SD, ddof 1, over the seed-level CV means) of the unconstrained XGB-level-F1 finalist, from the same L0 records:

| Sector | F1-macro | Acc | MAE | R² |
|---|---|---|---|---|
| S1 | 0.953 ± 0.022 | 0.960 ± 0.015 | 0.796 ± 0.092 | 0.988 ± 0.002 |
| S2 | 0.910 ± 0.022 | 0.957 ± 0.012 | 0.550 ± 0.030 | 0.983 ± 0.003 |
| S3 | 0.669 ± 0.025 | 0.782 ± 0.026 | 3.582 ± 0.318 | 0.764 ± 0.049 |
| S4 | 0.798 ± 0.025 | 0.892 ± 0.013 | 1.255 ± 0.069 | 0.957 ± 0.005 |
| S5 | 0.976 ± 0.003 | 0.974 ± 0.003 | 1.466 ± 0.127 | 0.988 ± 0.003 |

The ET-level-F1 5-seed means recomputed from the same file equal the values in your task table, for example S1 0.959 / 0.962 / 0.800 / 0.979.

### Q2. How is F1-macro computed now?

**Confirmed: it averages over the classes present in the target or the prediction of each fold.**

1. **Per outer fold.** `src/evaluation/metrics.py:30`:
   `f1_score(ct, cp, average="macro", labels=np.union1d(ct, cp), zero_division=0)`.
   - Labels = the union of the true and predicted classes **of that fold**.
   - `zero_division=0`.
   - Accuracy: `metrics.py:31`.
2. **Classes.** `src/features/trackm.py:39-45`, `agronomic_class`:
   - `np.digitize(v, [PWP, MADP, FC, SP], right=False)`, so the intervals are left-closed (A-08, `reports/ASSUMPTIONS.md:22`);
   - classes 0–4 = Danger, Stress, Optimal, Excess, Saturation;
   - thresholds per sector from paper Table 2 in `configs/phase1.yaml:18-23`.
   - Both target and prediction are classed from the **regression** output: there is no classifier.
3. **Seed level.** Mean of the 5 fold scores per (configuration, sector, seed). Code: `src/models/phase4.py:245-256` (`unit_rows`) and `src/evaluation/phase4_tables.py:29-44` (`load_level`). The R-22 seed-level CV mean is used, not pooled out-of-fold predictions.
4. **Reported value.** Mean ± SD (ddof 1) over the 5 seed-level means (`src/evaluation/p09_reports.py:61-62`; D-51 (1), `reports/DECISIONS.md:263`). Seeds 42–46: `configs/phase1.yaml:5`.
5. **Wording in the paper document.** `reports/paper/METHODS_AND_RESULTS.md:151`: "F1-macro averages over the classes present in the target or the prediction". This matches the code.

**One inconsistency to know about.**
- A-07 (`reports/ASSUMPTIONS.md:21`, Phase 1) said the comparison with Table 3 uses **pooled** out-of-fold metrics.
- Phase 4 and P-09 (D-51) use the **mean of fold scores** instead.
- The current primary definition for ET-level-F1 is therefore the fold mean (D-51), and this plan keeps it.
- `src/evaluation/f1_variants.py` already computes pooled, true-label-only, weighted and micro variants. It does this only for the Phase 1 L0 Adamo reproduction (`reports/tables/phase1_f1_variants.md`), not for ET.

### Q3. The 21 F1 features and where they are built

**Where.**
- The list: `ENG_FEATURES` in `src/features/engineered.py:22-29`, the same list as `ENG` in `configs/features.yaml`.
- Built by `build_engineered` in `src/features/engineered.py:32` and after it.
- For Track R, they are computed on the published rows by `track_r_engineered` in `src/models/phase4.py:60-69`, with the published 1.1 L/min flow rate (D-39).
- Cached in `data/interim/phase4/trackR_eng_sector{1..5}.csv`. These caches are **not committed** (`data/interim/` is gitignored), so Kaggle rebuilds them; see step 7.1.

**The 21 features:**
`sm_lag_1h, sm_lag_3h, sm_lag_6h, sm_lag_24h, sm_diff_1h, sm_diff_6h, sm_diff_24h, sm_mean_6h, sm_mean_24h, sm_min_24h, sm_max_24h, sm_trend_6h, hours_since_irrigation, water_vol_past_24h, hour_sin, hour_cos, doy_sin, doy_cos, temp_mean_24h, radiation_mean_24h, rain_mean_24h`.

**F1 = F0 (15) + these 21 = 36 inputs** (`configs/features.yaml`, key `F1`).

**Missing values.**
- F0 has no missing values in any sector.
- Rows with at least one missing ENG value: S1 2,641 of 9,531; S2 2,757 of 11,929; S3 1,084 of 1,118; S4 2,847 of 12,676; S5 3,149 of 11,814.
- `water_vol_to_24h` is never missing.
- ET and XGBoost receive the raw values with NaN (native NaN handling, D-19; `zoo.TREE_NATIVE_NAN`).

### Q4. Existing search spaces (`src/models/zoo.py`, `suggest`)

**Extra Trees** (`zoo.py:89-93`, shared with RF):

| Parameter | Range |
|---|---|
| `n_estimators` | int 100–500, step 50 |
| `max_depth` | int 3–16 |
| `min_samples_leaf` | int 1–50, log scale |
| `max_features` | float 0.3–1.0 |

Fixed: `random_state=seed`, `n_jobs=1` (`zoo.py:163-164`).

**XGBoost** (`zoo.py:100-107`, shared by `xgb` and `xgb_mono`):

| Parameter | Range |
|---|---|
| `n_estimators` | int 50–600, step 25 |
| `max_depth` | int 2–8 |
| `learning_rate` | 0.01–0.3, log scale |
| `subsample` | 0.5–1.0 |
| `colsample_bytree` | 0.5–1.0 |
| `min_child_weight` | 1–20, log scale |
| `reg_lambda` | 1e-3–10, log scale |

Fixed: `tree_method="hist"`, `random_state=seed`, `n_jobs=1` (`zoo.py:168-174`). `xgb_mono` sets `monotone_constraints` = +1 on every input in `zoo.WATER_INPUTS`. In F0 and F1 the only such input is `water_vol_to_24h`: `water_vol_past_4h` and `water_vol_past_24h` are not decision inputs.

**An XGBoost space already exists, so the fallback space in your task is not used.**

### Other facts found during the audit (they shape the plan)

1. **Existing code paths.**
   - `src/models/phase4.py` `run_task` and `tune` already run configurations A, B and C **exactly as Phase 4 did** (algorithms `xgb_mono` and `et` exist).
   - E, the class weights (3b) and the F1-aware selection (3c) cannot run through them. `tune` (phase4.py:135-166) builds every model through `make_candidate` → `zoo.Candidate` → `zoo.make_estimator`. That path accepts no `monotonic_cst` for ET and no `sample_weight`, and it keeps only the best trial by MAE.
2. **Phase 4 L0 had no cap hits.** No task was capped or re-run (`trials_designed` = `n_trials` = 30 for all 875 L0 tasks). The 524-s safety cap therefore never changed a result, and running without it gives the same results.
3. **Monotone ET is possible in the pinned version.** A capability probe on synthetic data with scikit-learn 1.9.1 (scratchpad, not project data) gave these results:
   - `ExtraTreesRegressor(monotonic_cst=…)` **fits with 10 % NaN** in the inputs;
   - the smallest prediction change when the constrained input rises is 0.0, so the prediction does not decrease.
   - The unit test in step 7.1 will check this properly.
4. **`n_jobs` does not change ET's predictions.** In the same probe, ET with `n_jobs=1` and `n_jobs=4` gave bit-identical predictions (max \|Δ\| = 0).
5. **Measured Phase 4 runtimes.** Per task, one thread per model, 4 workers on this laptop (4 physical cores): ET-level-F1, L0, 125 tasks = **12.95 CPU-h**; XGB-level-F1, L0 = **6.0 CPU-h**. The longest single trial was 58.2 s (ET) and 39.4 s (XGB).

---

## 2. Rules this plan follows (and three conflicts with CLAUDE.md that need your OK)

- **Add-only.**
  - No existing file is edited, moved, renamed, reformatted or deleted. That includes `results.csv`, `README.md`, `DECISIONS.md`, `REVIEW_PACKET.md` and `.gitignore`.
  - At the end of every step: `git diff --name-status 8935afb` must show only `A` lines, and `pytest tests` must pass unchanged.
- **Conflict 1: results.csv (CLAUDE.md rule 5).** Rule 5 says every run appends to `reports/results.csv`, but appending modifies an existing file. **Proposal:** Phase 7 writes the same columns to a new file, `reports/results_phase7.csv`.
- **Conflict 2: records (rules 7 and 12).** DECISIONS, ASSUMPTIONS and REVIEW_PACKET cannot be edited. **Proposal:** new files:
  - `reports/PHASE7_DECISIONS.md` for decisions and assumptions (IDs `P7-D01…`, `P7-A01…`);
  - `reports/PHASE7_REVIEW_PACKET.md` for checkpoints.
- **Conflict 3: code location and README (rule 10).** Rule 10 puts code in `src/` and the phase commands in the README. Your task names `scripts/phase5_merge_results.py`, but the repository has no `scripts/` folder. **Proposal:**
  - every script goes in `src/` as a `python -m` entry point (repository convention);
  - the commands go in a new `reports/PHASE7_README.md`.
- **Raw outputs.** `data/interim/` is gitignored, and `.gitignore` may not change. Phase 4 committed its raw records with `git add -f` (R-54), and Phase 7 does the same for `data/interim/phase7/`.
- **No new features.** This plan adds no input feature, so no new leakage test is needed. If one is ever added, it gets the "changing future values leaves the feature unchanged" test, as F1 has (`tests/test_engineered.py`).
- **Packages.** Nothing is installed locally. The notebook installs `requirements.txt` exactly as pinned on Kaggle or Colab.

---

## 3. Protocol shared by every new run (identical to Phase 4 L0)

| Item | Value | Source |
|---|---|---|
| Data | published preprocessed file per sector, unchanged; target `target_mean_24h` (rows i … i+143) | `load.load_published`, `phase4.track_r_data` |
| Outer CV | `StratifiedGroupKFold(5, shuffle=True, random_state=seed)`; 3-day groups; stratified on the target's class | `phase4.outer_folds` (purge=False) |
| Seeds | 42–46 (steps 7.2–7.4); 47–51 only in step 7.5 | `configs/phase1.yaml:5` |
| Inner CV | `StratifiedGroupKFold(3, shuffle=True, random_state=seed)` inside each outer training fold | `phase4.inner_folds` |
| Tuning | Optuna TPE, `TPESampler(seed=seed)`, **30 trials**, objective = mean inner MAE; `study.optimize(n_jobs=1)` | `phase4.tune` |
| Time caps | none (budget = 30 trials). Phase 4 L0 had 0 cap hits, so this is equivalent | §1, fact 2 |
| Refit | best trial refitted on the whole outer training fold, scored on the outer test fold | `phase4.run_task` |
| Metrics | `regression_and_class_metrics`: MAE, RMSE, R², F1-macro, accuracy, max \|err\|, bias | `src/evaluation/metrics.py` |
| Aggregation | seed-level value = mean of the 5 fold scores; reported = mean ± SD (ddof 1) over the 5 seeds, plus the seed range (min–max) | D-51 (1) |
| "Mean over sectors" | unweighted mean of the 5 sectors' values | R-55 |
| Monotone +1 | on `water_vol_to_24h` only | `zoo.WATER_INPUTS` |

**Parallelism (P7-D01, needs your OK; this deviates from your wording).** You asked for `n_jobs=-1` inside the model. I propose to keep **one thread per model** and run **4 tasks in parallel**: joblib loky in the notebook, and the parent process appends each finished task to the record file. Reasons:
- `zoo.make_estimator` hard-codes `n_jobs=1` for ET and XGBoost. Changing that needs either an edit (forbidden) or a second copy of the estimator factory (the rules ask to reuse code, not copy it).
- It is the exact code path that produced the Phase 4 records, which matters for the reproduction gate. Phase 4's N-2 identity test also showed this setup is bit-identical across worker counts.
- XGBoost's thread count has not been shown to leave predictions unchanged, whereas task-level parallelism cannot change any result.

Optuna still runs with `n_jobs=1` and a fixed TPE seed, and XGBoost still uses CPU `hist` with a fixed `random_state`. If you prefer `n_jobs=-1`, I would add a wrapper factory in `src/models/phase7.py` and treat the gate as the test of it.

---

## 4. Experiments (pre-registered)

Labels used in every table: **A … E** (step 7.2); suffix **-w** (class-weighted, 3b); suffix **-f1sel** (F1-aware trial choice, 3c); **ENS** (ensemble). References: **R** (Adamo reproduction, A-05, untuned) and **P** (persistence), both already recorded in Phase 4 L0.

### Step 7.2: ablation (seeds 42–46, 30 trials)

| ID | Algorithm (`algo`) | Target | Features | Monotone +1 on W | How it runs |
|---|---|---|---|---|---|
| A | XGBoost (`xgb_mono`) | level | F0 (15) | yes | `phase4.tune` / `run_task` path, unchanged |
| B | XGBoost (`xgb_mono`) | level | F1 (36) | yes | as A |
| C | Extra Trees (`et`) | level | F0 (15) | no | as A |
| D | Extra Trees (`et`) | level | F1 (36) | no | = ET-level-F1. **Reuse Phase 4 L0 records only if the step 7.1 gate passes**; otherwise re-run in the new environment |
| E | Extra Trees + `monotonic_cst` | level | F1 (36) | yes | new wrapper (§6) |

**Reference row (not an experiment): XGB-level-F1 without the constraint**, already recorded in Phase 4 L0 (5 seeds, 30 trials). It is reported as "Phase 4 record" and used only for the descriptive "cost of the monotone constraint" (B − XGB-level-F1). It is reused only if the extra XGB check in the gate passes (§5, step 7.1).

**Analysis, fixed now.**
1. **Results per configuration, sector and metric** (F1-macro, accuracy, MAE, R², RMSE, max \|err\|, bias): mean ± SD over seeds and the seed range.
2. **Table 3 cells.** Each configuration gets two counts over the 20 cells:
   - cells where the 5-seed mean beats the printed value: lower MAE; higher F1, accuracy, R². A tie at the paper's 2-decimal precision is marked "equal at the paper's precision", as in D-51;
   - cells where the printed value lies inside the seed range.
3. **Effect decomposition** per sector and metric. Folds depend only on the seed, so every difference is **paired by seed**. Report the mean paired difference and "better in k/5 seeds".
   - Feature effect: B − A and D − C.
   - Algorithm effect: D − B and C − A.
   - Constraint effect: E − D (ET) and B − XGB-level-F1 (XGB, reference row).
4. **Water response.** Same method as P-09 / D-51 (3):
   - refit each seed-42 fold model from its recorded hyperparameters on the recorded training rows;
   - check it reproduces the recorded fold predictions (tolerance 1e-6, as `p09.identity_tol`);
   - compute Δ = f(x, w + Δw) − f(x, w) for Δw = +10, +30, +60, +120 and +180 min × 1.1 L/min (A-26), on every row, out of fold (A-27);
   - report the median Δ and the share of rows with Δ < 0.
   - **Assertion:** share(Δ < 0) = 0 exactly for A, B, E, every monotone -w / -f1sel variant and ENS. The run fails loudly otherwise.
5. **Outputs.** Tables `reports/tables/phase7_ablation_*.csv`; figures `reports/figures/phase7_*` (PNG 300 dpi + PDF, P-09 style, captions describe content and carry no figure numbers); a section in `reports/PHASE7_RESULTS.md`.

### Step 7.3: F1-macro investigation

**3a. Definition audit (no training).** Uses the recorded out-of-fold predictions of A–E and these definitions:

| Code | Definition |
|---|---|
| `primary` | current: per fold, labels = union of fold true/pred classes, `zero_division=0`, mean of folds |
| `fixed5` | per fold, labels = all 5 classes, `zero_division=0`, mean of folds |
| `pooled` | per seed, one score on the pooled out-of-fold predictions of the 5 folds (union labels) |
| `weighted` | weighted F1 (per fold, mean of folds) |
| per class | F1 per class, plus a confusion matrix per sector (seeds pooled; counts and row-normalised) |

**3a outputs.**
- Which classes drive the gap to the paper in S1, S2, S4 and S5. Per sector: per-class F1 and support, and each class's contribution to the macro mean.
- Which definition, if any, gives F1-macro > accuracy in S1, S2 and S5 on our data, as the paper shows.
- This is a **sensitivity analysis only. The primary definition does not change.**

**3b. Class-weighted training.** Configurations: **D** and **the best monotone configuration of step 7.2**, i.e. B or E, whichever has the lower mean sector MAE (unweighted over sectors, mean over seeds; D-48 rule). Ties go to B, the lower ID.

Weights:
- w_i = 1 / share of row i's target class in **the rows the model is fitted on**: the inner training rows during tuning and the outer training rows at the refit;
- then normalised to mean 1;
- then clipped at 10, with no renormalisation after the clip.

Everything else is unchanged: protocol, 30 trials, and the objective (inner **unweighted** MAE). No weight uses an outer or inner validation row.

**3c. F1-aware trial selection (no weights).** Same two configurations.
- Among the 30 trials of each outer fold, the **eligible** trials are those with finite inner MAE ≤ 1.05 × the best inner MAE.
- Among them, pick the highest inner-CV F1-macro: the primary definition on each inner validation fold, mean over the 3 inner folds.
- Ties: lower inner MAE, then lower trial number.
- The chosen trial is refitted on the outer training fold and scored on the outer test fold.
- Only inner folds are used, and **the trial sequence is identical** to the MAE-selected run: same sampler seed, same objective.

So:
- for **B or E**, 3c needs **no new tuning**. The step 7.2 runs record every trial (parameters, inner MAE per fold, inner F1 and accuracy), and 3c only refits;
- for **D**, the Phase 4 records hold no trial history, so D is re-tuned once with history. **Bonus check:** the MAE-selected trial of that re-run must reproduce all 125 Phase 4 D tasks exactly (reported as max \|Δ\|).

**3b and 3c outputs:** every metric, the paired change against the unweighted / MAE-selected version (k/5 seeds), the Table 3 cell counts and the water response.

### Step 7.4: ensemble (no new tuning)

**Members.**
- XGB member: the best monotone XGB configuration among A, B and any monotone XGB -w / -f1sel variant run in 7.3.
- ET member: the best monotone ET configuration among E and any E-w / E-f1sel variant.
- "Best" = lowest mean sector MAE (D-48 rule), fixed now. The F1 results are not used for this choice.

**Prediction.** 0.5 × XGB + 0.5 × ET, averaged on the same (sector, seed, outer fold) out-of-fold predictions. The weights are **not tuned**. Metrics use the same per-fold → per-seed aggregation.

**Water check.** Refit both members for seed 42 from their recorded hyperparameters (D-51 method), average them, compute Δ, and assert share(Δ < 0) = 0.

**Caveat, reported with the result.** Choosing the members on the same folds that are then reported is slightly optimistic (as D-41).

### Step 7.5: confirmation, then the final report

**After you and your supervisor pick a candidate:**
- run it on **fresh seeds 47–51**, never used for any choice;
- run **ET-level-F1 and R** on the same seeds, so the comparisons are paired;
- report whether the advantage over the paper (Table 3 cells) and over ET-level-F1 (paired, k/5 seeds) holds.

**Optional, only if you approve it:** a purged grouped CV that removes from training the 143 rows before each test block. It runs for the candidate, ET-level-F1 and A. This is a new purge function in `src/models/phase7.py`: Phase 4's `purge_train` (L1) uses different information intervals, and B-02 is still open. It is reported as a separate robustness table, never mixed with the paper comparison.

**`reports/PHASE7_RESULTS.md`** will contain:
- environment, versions, commit and gate result;
- every configuration's full tables;
- Table 3 comparison tables in the format of `reports/supervisor/COMPARISON.md`: published | ours mean ± SD | seed range | absolute and relative difference | outcome;
- the effect decomposition, the water check and the F1 analysis;
- the limitations. These include: all values are CV estimates under a protocol where neighbouring blocks share target readings; and calendar features let the model interpolate between neighbouring dates (P-09 note 1);
- an evidence map from every number to its source file.

**No new final model is declared.**

### What I will not do
- Change the primary metric definition, the folds or the seeds.
- Choose anything on outer test folds.
- Drop a configuration that loses.
- Edit any existing file.

Anything added after seeing results is labelled **"exploratory"** in every table.

---

## 5. Step 7.1: environment, notebook, merge script and reproduction gate

**Code on Kaggle (P7-D02, needs your OK).** Nothing has been pushed (R-41: "push nothing until 'push approved'").
- **Recommended:** `git archive` a zip of the fixed commit. You upload it as a **private Kaggle dataset**. The notebook unzips it and prints the commit hash, read from a `COMMIT` file written into the zip (the zip comment written by `git archive` holds the same hash).
- **Alternative:** clone from GitHub with a token read from Kaggle or Colab Secrets. This needs "push approved" for the branch.

**Data.** The dataset folder (459 MB) is uploaded as a private Kaggle dataset (CC BY 4.0, attribution in `data/README.md`). The notebook:
- **verifies the SHA-256 of all 32 files** against `reports/tables/phase4_dataset_manifest.csv` (`sha256_ours`), and stops on any mismatch or missing file;
- links the dataset folder into the code root under its expected name (`configs/paths.yaml` stays unchanged);
- **rebuilds** the uncommitted `trackR_eng_sector*.csv` caches and checks them against a new hash file `reports/tables/phase7_cache_manifest.csv`, which I make locally from the current caches in step 7.1.

**Notebook `notebooks/phase7_runner.ipynb` (Kaggle and Colab).**
1. Detects the platform.
2. Gets the code (zip or token) and prints the commit.
3. `pip install -r requirements.txt` and prints the versions of Python, numpy, scikit-learn, xgboost, optuna and pandas, plus `os.cpu_count()`. It **fails loudly** if any pinned package version differs. The Python version is printed and recorded; a different Python minor version is a warning, and the gate decides whether it matters.
4. **One parameter cell:** configurations, sectors, seeds, outer folds, workers, output folder.
5. **Runs tasks** (configuration × sector × seed × outer fold). Each finished task is appended at once (fsync) to `tasks.jsonl` with:
   - metrics, best parameters and **all trial records** (parameters, inner MAE per fold, inner F1 and accuracy);
   - the **out-of-fold predictions** (test indices + predictions);
   - library versions, platform, CPU count, commit and runtime.
   - **Resume:** finished task keys are skipped.
6. **Output:** `/kaggle/working/phase7/` on Kaggle; a Google Drive folder on Colab. Zipped at the end, and after every chunk.

**Merge script `src/evaluation/phase7_merge.py`** (`python -m src.evaluation.phase7_merge --config configs/phase7.yaml --zip <file> …`):
- unzips into `data/interim/phase7/<level>/`;
- writes each task's predictions also as `pred/<key>.npz` in the Phase 4 format, so the existing readers work;
- validates the records: no duplicate keys, no missing tasks for the declared chunk, identical library versions, commit and Python version across tasks, and fold indices equal to `phase4.outer_folds`.

**Gate check.** For ET-level-F1, seed 42, all 5 folds, S3 first and then S2: per fold, the max \|Δ\| of predictions, \|Δ\| of each metric, and the parameters, all compared with `data/interim/phase4/L0/tasks.jsonl` and `pred/*.npz`.
- **Identical** (max \|Δ\| = 0 and equal parameters) → Phase 4 ET-level-F1 records are reused for D.
- **Otherwise** → D is re-run for all sectors and seeds in the new environment, and every Phase 7 comparison stays within the new environment.

**Proposed extra in the gate (cheap):** XGB-level-F1, seed 42, S3, 5 folds, about 7 CPU-min. If identical, the unconstrained XGB reference row and R can be reused; otherwise they are re-run in the new environment.

**Local smoke test.** S3, seed 42, outer fold 0, **3 trials**, configurations A–E plus the -w and -f1sel code paths. It only checks that the pipeline runs end to end. Its timings set the Kaggle chunk plan.

**New unit tests** (`tests/test_phase7_*.py`, all in new files):
1. **Monotone ET.** `ExtraTreesRegressor(monotonic_cst)` in the pinned scikit-learn fits with NaN in other inputs. Raising only `water_vol_to_24h` never lowers the prediction, on synthetic data and on S3 rows.
2. **The wrappers equal the existing path.**
   - The weighted wrapper with all weights = 1 → same predictions as `zoo.Candidate`.
   - The monotone ET wrapper with `monotonic_cst=None` → same predictions as `zoo.Candidate("et")`.
   - The new tuning function with default settings → same trials, best parameters and values as `phase4.tune` (S3, 3 trials).
3. **Weights.** Computed on training rows only: changing validation-row targets leaves the weights unchanged. Mean 1 before the clip; maximum ≤ 10.
4. **F1-aware selection.**
   - It only looks at trial records.
   - It picks within 5 % of the best MAE.
   - Tie-breaks as specified.
   - It never sees outer-test data: the function signature holds no outer-test input.
5. **Merge script.** Rejects duplicate keys, missing tasks and mismatched versions.

---

## 6. New files and reused code

### New files (the complete list; nothing else is created)

| File | Purpose |
|---|---|
| `reports/PHASE7_PLAN.md` | this plan (step 7.0) |
| `reports/PHASE7_DECISIONS.md` | Phase 7 decisions and assumptions (P7-D…, P7-A…), each recorded before acting |
| `reports/PHASE7_REVIEW_PACKET.md` | one checkpoint section per step |
| `reports/PHASE7_README.md` | one command per step, notebook instructions, chunk plan |
| `reports/PHASE7_RESULTS.md` | results (steps 7.2–7.5) |
| `configs/phase7.yaml` | inherits `configs/phase4.yaml`; experiment list, trials, seeds, weights rule, 3c tolerance, water scenarios, output dir |
| `src/models/phase7.py` | runner: task list, task execution, trial recording, wrappers (weighted, monotone ET), new tuning function, F1-aware refit, ensemble, optional strict purge |
| `src/evaluation/phase7_merge.py` | merge + validation of the Kaggle zips; reproduction-gate comparison |
| `src/evaluation/phase7_analysis.py` | tables, Table 3 counts, decomposition, F1 definitions, water response, figures, evidence map |
| `notebooks/phase7_runner.ipynb` | Kaggle / Colab runner |
| `tests/test_phase7_wrappers.py`, `tests/test_phase7_selection.py`, `tests/test_phase7_merge.py` | unit tests (§5) |
| `reports/tables/phase7_*.csv`, `reports/figures/phase7_*.{png,pdf}` | outputs |
| `reports/tables/phase7_cache_manifest.csv` | SHA-256 of the Track R feature caches |
| `reports/results_phase7.csv` | Phase 7 results rows (instead of appending to results.csv) |
| `data/interim/phase7/…` | raw task records (committed with `git add -f`) |

### Existing code imported and reused unchanged

| What | Where |
|---|---|
| config loading, seeds | `src/utils.py`: `load_config`, `set_seeds`, `git_commit` |
| data loader | `src/data/load.py`: `load_published`, `feature_sets` |
| Track R data + F0/F1 features, feature caches | `src/models/phase4.py`: `track_r_data`, `track_r_engineered`; `src/features/engineered.py`: `ENG_FEATURES`, `build_engineered` |
| outer / inner folds, 3-day groups | `src/models/phase4.py`: `outer_folds`, `inner_folds`; `src/data/split.py`: `block_groups`, `purge_train` (optional robustness only) |
| class thresholds and classes | `configs/phase1.yaml` `thresholds`; `src/features/trackm.py`: `agronomic_class` |
| metrics | `src/evaluation/metrics.py`: `regression_and_class_metrics` |
| tuning loop (A, B, C, D) | `src/models/phase4.py`: `tune`, `make_candidate`, `fit_predict`, `run_task`, `task_key`, `read_tasks` |
| models and search spaces | `src/models/zoo.py`: `suggest`, `make_estimator`, `Candidate`, `WATER_INPUTS`, `W` |
| reproduction | `src/models/adamo.py`: `make_adamo` (R rows, step 7.5) |
| Phase 4 record readers | `src/evaluation/phase4_tables.py`: `load_level`, `persistence_units`; `src/evaluation/p09_reports.py`: `recorded_pred`, `ms` |
| results row stamping | `src/evaluation/runlog.py`: `append_results`, which writes to the **new** file `reports/results_phase7.csv` |

### How each experiment that the existing code cannot run is done without editing it

| Need | New code (in `src/models/phase7.py`) | Why the original cannot do it |
|---|---|---|
| E: `monotonic_cst` in ET | `MonoETCandidate(zoo.Candidate)`: overrides `fit` to build `ExtraTreesRegressor(random_state=seed, n_jobs=1, monotonic_cst=[+1 on W], **params)`; everything else inherited | `zoo.make_estimator("et")` passes no `monotonic_cst` |
| 3b: sample weights | `WeightedCandidate(zoo.Candidate)`: `fit(Xraw, Xff, y, sample_weight)` passes the weights to the model's `fit`, for ET and XGB (level target); `class_weights(ycls_train, clip)` computes them from the fitted rows only | `Candidate.fit` and `phase4.fit_predict` take no weights |
| 3b, 3c, E: tuning | `tune7(cfg, factory, data, tr, s, seed, trials, weights=…)`: the same loop as `phase4.tune`, reusing `phase4.inner_folds`, `zoo.suggest` and the same TPE seed and objective. It stores per trial the inner MAE per fold, inner F1 and inner accuracy (Optuna `user_attrs`). Unit test: with the default factory, it equals `phase4.tune` | `phase4.tune` hard-codes `make_candidate` and keeps only the best trial |
| 3c: trial choice | `select_f1_aware(trials, tol=0.05)`: a pure function on the trial records | `phase4.tune` returns `study.best_params` only |
| A, B, C, D trial history | runs through `tune7` with the default factory. It is the same computation as `phase4.tune`, proved by the equivalence test, and also records the trials | as above |
| ENS | `phase7_analysis.ensemble` averages recorded predictions; members are refitted for the water check from recorded parameters | no ensemble code exists |
| water response for any config | `phase7_analysis.water_response`: the D-51 (3) method for any (factory, parameters), with an identity check | `p09_reports.sensitivity` is hard-wired to ET-level-F1 and R |
| optional strict purge | `strict_purge(tr, te, horizon_rows=143)`: drops the 143 rows before each test block | `split.purge_train` uses information intervals (L1, B-02) |

If any of these turns out to be impossible without changing an existing file, I stop and ask: file, exact change, and why a new file cannot do it.

---

## 7. Expected number of model fits

One tuned task = 30 trials × 3 inner fits + 1 refit = **91 fits**. One configuration = 5 sectors × 5 seeds × 5 folds = 125 tasks = **11,375 fits**.

| Step | Runs | Fits |
|---|---|---|
| 7.1 gate | ET-level-F1 S3 + S2, seed 42 (10 tasks); + XGB-level-F1 S3 (5 tasks) | 1,365 |
| 7.1 smoke (local) | 5–9 code paths × 1 task × (3 × 3 + 1) fits | ≈ 90 |
| 7.2 | A, B, C, E tuned (D reused if the gate passes) | 45,500 (56,875 with D) |
| 7.2 water check | 6 configs (A–E + XGB-level-F1 reference) × 25 seed-42 fold refits | 150 |
| 7.3b | D-w and (B-w or E-w) | 22,750 |
| 7.3c | best monotone: refits only (125); D: re-tune with history (11,375) | 11,500 |
| 7.3 water check | 4 configs × 25 | 100 |
| 7.4 | none for the metrics; 50 refits for the water check | 50 |
| 7.5 | candidate + ET-level-F1 on seeds 47–51 (2 × 11,375) + R (125) | 22,875 |
| 7.5 optional purge | 3 configs × 11,375 | 34,125 |

## 8. First runtime estimate (refined by the smoke test in step 7.1)

**Basis.**
- Phase 4 measured per-task times on this laptop, one thread per model (§1, fact 5).
- For configurations Phase 4 never ran with 30 trials, the time is scaled by their screen-time ratio. This uses seed 42, 10 trials and 7 workers, with the same contention for all of them.
- E is unknown: monotone ET has not been timed. I assume 1.0–1.5 × D.

| Configuration | CPU-h (this laptop, 125 tasks, 30 trials) | Basis |
|---|---|---|
| A `xgb_mono` F0 | ≈ 2.4 | 0.40 × XGB-level-F1 L0 (screen-time ratio) |
| B `xgb_mono` F1 | ≈ 6.3 | 1.05 × XGB-level-F1 L0 |
| C `et` F0 | ≈ 5.9 | 0.45 × ET-level-F1 L0 |
| D `et` F1 | 12.95 measured (0 if the gate passes) | Phase 4 L0 |
| E `et` + mono F1 | ≈ 13–19 (unknown overhead) | assumption |

| Step | CPU-h (laptop) |
|---|---|
| 7.1 gate | ≈ 0.9 |
| 7.2 | ≈ 28–34 (41–47 if D is re-run) |
| 7.3 | ≈ 32–45 (3b 19–32, 3c ≈ 13.2) |
| 7.4 | < 0.2 |
| 7.5 | ≈ 26–32, plus the optional purge ≈ 22–38 |

**Kaggle wall time.**
- Kaggle CPU notebooks have **4 vCPUs** and a **12-h session limit**. The 4 vCPUs are likely 2 physical cores with hyper-threading, and their per-thread speed relative to this laptop is unknown until the gate.
- With 4 workers, wall time ≈ CPU-h ÷ (2.5 … 4) ÷ (Kaggle speed ratio).
- **Step 7.2 is therefore about 7–14 h of Kaggle wall time if Kaggle matches the laptop, and up to about 20 h if it is 0.7× as fast.** That is **2–3 sessions**.
- Colab (free) usually has 2 vCPUs: about twice as slow.

**Chunking rule.**
- One chunk = one configuration × a set of sectors, with an estimated wall time ≤ 9 h, leaving 3 h of margin in a 12-h session.
- S3 is tiny, so it rides with any chunk.
- The runner is resume-safe: a session cut off loses at most the tasks in progress, one per worker.
- The exact chunk list goes into `PHASE7_README.md` at step 7.1, from the smoke and gate timings.

Every chunk is far above the 30-min line of CLAUDE.md rule 9, so this is the warning: **no long run happens on this laptop.** Locally only the smoke test runs, a few minutes.

---

## 9. Decisions needed from you before step 7.1

1. **Phase number 7** (phase5 and phase6 are taken), branch `phase7-followup`.
2. **P7-D01:** one thread per model + 4 parallel tasks, instead of `n_jobs=-1` inside the model (§3).
3. **P7-D02:** code delivered to Kaggle as a `git archive` zip in a private Kaggle dataset; no push. The alternative is GitHub + token, which needs "push approved".
4. **Conflicts with CLAUDE.md:**
   - `reports/results_phase7.csv` instead of appending to `results.csv`;
   - new `PHASE7_DECISIONS.md` / `PHASE7_REVIEW_PACKET.md` / `PHASE7_README.md` instead of editing the existing ones;
   - the merge script in `src/evaluation/` rather than `scripts/`.
5. **Optional XGB-level-F1 S3 check in the gate**, so the unconstrained XGB reference row can be reused.
6. **3c for D needs a full D re-tune** (about 13 CPU-h). It also gives a 125-task identity check of D in the new environment.

---

## 10. Addendum at the start of step 7.1 (2026-12-12, before any run)

### 10.1 Configuration F (P7-D05)
If the XGB part of the gate passes, the existing Phase 4 L0 run of **XGB-level-F1 without the constraint** (5 seeds, 30 trials, tag `v1.1-trackR`) is **configuration F**. It appears in every Phase 7 table, labelled **"existing Phase 4 run"**. The constraint effect is then B − F for XGBoost and E − D for Extra Trees, paired by seed. If the gate does not pass, F is re-run in the new environment like D.

### 10.2 Per-trial records for 3c (request b): confirmed for every configuration
- **Every configuration runs through `tune7`** (`src/models/phase7.py`), including A, B, C, D and F. In every trial it records, as Optuna user attributes:
  - the inner-CV MAE of each of the 3 inner folds;
  - the inner-CV F1-macro of each inner fold (primary definition: `regression_and_class_metrics`, the inner validation rows only) and their mean `inner_f1`;
  - the inner accuracy of each fold and their mean.
- **Nothing else changes:** the objective value, the TPE sampler and its seed, and the trial count.
- **Tests** (`tests/test_phase7_selection.py`):
  - `test_tune7_equals_phase4_tune`: `tune7` gives the same best parameters and bit-identical refit predictions as `phase4.tune`, for ET-F1 (3 trials) and monotone XGB-F0 (12 trials, past TPE's 10 random start-up trials);
  - `test_recording_changes_nothing`: with and without the recording, the trial parameters, objective values, chosen trial and refit predictions are identical (monotone XGB-F0, and weighted monotone ET-F1), and every recorded trial carries what 3c needs;
  - `test_f1sel_task_uses_only_trial_records`: the 3c choice and refit use the trial records only.
- The merge script also refuses any record in which a complete trial has no inner F1.

### 10.3 XGB-level-F1 without the constraint: Table 3 comparison from existing records (request c)
**Source.** `data/interim/phase4/L0/tasks.jsonl` (tag `v1.1-trackR`), read by `python -m src.evaluation.phase7_analysis --stage table3-existing --which F`. Written to `reports/tables/phase7_F_table3.{csv,md}` and `phase7_F_table3_summary.csv`. **No training.**

**Conventions** (those of COMPARISON.md):
- ± = SD (ddof 1) over the 5 seed-level CV means;
- outcome = the 5-seed mean against the printed value, with "equal at 2 d.p." added where the rounded values match.

**Check of the function.** The same function run on ET-level-F1 (`phase7_D_table3.*`) gives the P-09 counts exactly: 14/20 cells, 1 equal at 2 d.p., F1 1/5, accuracy 4/5, MAE 5/5, R² 4/5, 18/20 better than the reproduction.

| Sector | Metric | Published (Table 3, p. 11) | F: mean ± SD (5 seeds) | Seed range | F − published | Outcome | Published inside seed range |
|---|---|---|---|---|---|---|---|
| 1 | F1-macro | 0.97 | 0.953 ± 0.022 | 0.915 to 0.968 | -0.017 (-1.8 %) | NOT better | no |
| 1 | Accuracy | 0.95 | 0.960 ± 0.015 | 0.934 to 0.971 | +0.010 (+1.0 %) | better | yes |
| 1 | MAE | 1.71 | 0.796 ± 0.092 | 0.733 to 0.955 | -0.914 (-53.4 %) | better | no |
| 1 | R² | 0.89 | 0.988 ± 0.002 | 0.985 to 0.990 | +0.098 (+11.0 %) | better | no |
| 2 | F1-macro | 0.97 | 0.910 ± 0.022 | 0.886 to 0.943 | -0.060 (-6.2 %) | NOT better | no |
| 2 | Accuracy | 0.96 | 0.957 ± 0.012 | 0.937 to 0.970 | -0.003 (-0.3 %) | NOT better (equal at 2 d.p.) | yes |
| 2 | MAE | 0.60 | 0.550 ± 0.030 | 0.513 to 0.598 | -0.050 (-8.3 %) | better | no |
| 2 | R² | 0.99 | 0.983 ± 0.003 | 0.980 to 0.988 | -0.007 (-0.7 %) | NOT better | no |
| 3 | F1-macro | 0.66 | 0.669 ± 0.025 | 0.636 to 0.700 | +0.009 (+1.4 %) | better | yes |
| 3 | Accuracy | 0.76 | 0.782 ± 0.026 | 0.746 to 0.815 | +0.022 (+2.9 %) | better | yes |
| 3 | MAE | 3.69 | 3.582 ± 0.318 | 3.143 to 3.963 | -0.108 (-2.9 %) | better | yes |
| 3 | R² | 0.65 | 0.764 ± 0.049 | 0.704 to 0.831 | +0.114 (+17.6 %) | better | no |
| 4 | F1-macro | 0.92 | 0.798 ± 0.025 | 0.755 to 0.818 | -0.122 (-13.3 %) | NOT better | no |
| 4 | Accuracy | 0.87 | 0.892 ± 0.013 | 0.871 to 0.904 | +0.022 (+2.5 %) | better | no |
| 4 | MAE | 2.07 | 1.255 ± 0.069 | 1.184 to 1.368 | -0.815 (-39.4 %) | better | no |
| 4 | R² | 0.92 | 0.957 ± 0.005 | 0.950 to 0.962 | +0.037 (+4.0 %) | better | no |
| 5 | F1-macro | 0.98 | 0.976 ± 0.003 | 0.973 to 0.980 | -0.004 (-0.4 %) | NOT better (equal at 2 d.p.) | yes |
| 5 | Accuracy | 0.95 | 0.974 ± 0.003 | 0.971 to 0.977 | +0.024 (+2.5 %) | better | no |
| 5 | MAE | 2.08 | 1.466 ± 0.127 | 1.258 to 1.591 | -0.614 (-29.5 %) | better | no |
| 5 | R² | 0.98 | 0.988 ± 0.003 | 0.985 to 0.992 | +0.008 (+0.8 %) | better | no |

**Counts** (`phase7_F_table3_summary.csv`):
- F's mean beats the published value in **14 of 20** cells: F1-macro 1/5, accuracy 4/5, MAE 5/5, R² 4/5.
- None of the 14 is equal at 2 d.p. Two of the six losses are equal at 2 d.p.: S2 accuracy and S5 F1-macro.
- The published value lies inside F's seed range in 6 of 20 cells.
- F is better than our reproduction in all 5 seeds in 18 of 20 Table 3 cells (`phase7_F_table3.csv`).

**Descriptive note** (no decision is taken from it):
- F loses the same six cells as ET-level-F1: F1-macro in S1, S2, S4 and S5, and accuracy and R² in S2.
- Against ET, F is closer to the paper on F1-macro in S2 (0.910 vs 0.892) and S5 (0.976 vs 0.974), and further away in S1 and S4.
- Its F1-macro seed SDs are larger than ET's in S1–S4 (0.022–0.025 against 0.005–0.020) and smaller in S5 (0.003 against 0.005).

### 10.4 Implementation choices made at step 7.1 (recorded in PHASE7_DECISIONS.md)
| Decision | Choice |
|---|---|
| P7-D10 | all configurations go through `tune7` (equal to `phase4.tune`, tested), not through `phase4.run_task` |
| P7-D11 | 3b weight details: classes = the agronomic class of the row's target; computed separately for every inner training fold and for the outer refit |
| P7-D12 | the 3c choice is a separate cheap task (`*-f1sel`): it reads the base configuration's recorded trials and refits once per outer fold |
| P7-D13 | the notebook's parameter cell may define a chunk directly (configurations, sectors, seeds, folds), so later chunks need no new commit. The merge requires identical Python and package versions across all tasks; records from different commits are accepted only if `git diff` shows no change under `src/` between those commits |
| P7-A01 | feature-cache hashes are taken with CRLF normalised to LF (pandas writes `os.linesep`; Windows vs Linux) |

## 11. Addendum after checkpoint 7.3 (2026-12-13, before any step 7.4, 7.5 or purge run): purged CV, pre-registered

Approved by the member as a separate robustness table (P7-D24). It replaces the optional purge of §4 step 7.5 (which
purged one side only and also included ET-level-F1).

**Question.** Does the candidate still beat A when the overlap between training and test target windows is removed?

**Why 143 + 143 rows.** The target of row i is the mean of rows i … i+143 of the sector's published file (§3). For a
test block of consecutive rows a … b:
- a training row j < a has a window reaching into the block if j + 143 ≥ a, i.e. j ∈ [a − 143, a − 1];
- a training row j > b has a window overlapping the window of row b if j ≤ b + 143, i.e. j ∈ [b + 1, b + 143].

**Definition (`strict_purge`, new function in `src/models/phase7.py`).**
1. Outer folds exactly as L0: `phase4.outer_folds(cfg, data, seed, purge=False)`; the test rows are unchanged.
2. Test blocks = maximal runs of consecutive row positions in the outer test fold (positions = rows of the sector's
   file in file order, as used by every Phase 4/7 task).
3. Remove from the outer training rows every position in [a − 143, a − 1] ∪ [b + 1, b + 143] for every block
   [a, b] (clipped to the sector's rows).
4. Tuning (30 Optuna trials, TPE, seed = outer seed, mean inner MAE) runs on the purged outer training rows with the
   L0 inner folds (`phase4.inner_folds(..., purge=False)`); the inner folds are not purged. The refit uses the purged
   rows. Everything else as in the configuration's L0 task.
5. Only target-window overlap is purged. The F1 lag features look back in time and are not affected by the purge.

**Runs.** Candidate (E, or B and E if ENS becomes the candidate under P7-D23) and A; seeds 42–46; 5 outer folds;
5 sectors; Kaggle (P7-D17: compared only with the Kaggle L0 records of the same configurations). Labels `<c>-pg`.

**Report (`phase7_purge_*` tables).**
- Rows removed per (sector, seed, fold), and the share of the outer training fold.
- Per configuration, sector and metric: purged vs L0 (seed-paired difference, k/5).
- Head-to-head under purge: candidate − A per sector and metric (mean of seed-paired differences, k/5 seeds), the
  number of the 20 Table 3 cells where the candidate's mean is better, and the difference in mean sector MAE; the
  same numbers under L0 beside them.
- **Pre-registered reading:** "the candidate still beats A under purge" if, under purge, its mean sector MAE is lower
  than A's **and** it is better on the mean in more than 10 of the 20 cells. Otherwise the table says it does not.
- These numbers are never compared with the paper's Table 3 and never mixed into the paper comparison.

**Run order.** 7.4 (no training) → checkpoint → 7.5 on Kaggle → purged CV on Kaggle. Code for 7.5 and the purge is
committed before its runs.

## 12. Amendment to §11 (2026-12-13, before any purged run; P7-D26)

1. **Inner folds purged too** (member's decision). In tuning, each inner training fold is purged against its inner
   validation fold with the same rule (143 rows before and after every block of consecutive rows). Item 4 of §11 is
   replaced.
2. **Runs:** A-pg, B-pg, E-pg (so ENS-pg = 0.5 B-pg + 0.5 E-pg can be built), seeds 42–46, sectors 1, 2, 4, 5.
3. **Sector 3 is not estimable.** Fold-structure check (no model run): S3 has 1118 rows and 7–9 test blocks per
   outer fold; after the outer purge 0 training rows remain in 3 of 5 folds and at most 97 rows in the others, in
   every seed 42–46; the inner purge leaves 0. The other sectors keep 63–83 % of the outer training rows and
   32–48 % after the inner purge (min 1821 rows). S3 is reported with these counts as "not estimable under the purge".
4. **Reading:** "the candidate still beats A under purge" if its mean MAE over sectors 1, 2, 4, 5 is lower than
   A's and it is better on the mean in more than 8 of their 16 Table 3 cells. L0 numbers beside it use the same
   four sectors.
5. **Also reported** (member's decision): E vs A head-to-head under purge, and how much every metric changes from
   L0 to purged per configuration and sector (seed-paired, k/5). Never mixed into the paper comparison.
