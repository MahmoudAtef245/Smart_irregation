# Phase 8 plan: simple baselines, then paper-ready material

**Status:** pre-registered at step 8.0 (2026-12-13), before anything in Phase 8 is computed. Branch `phase7-followup`; nothing is pushed.

**Rules carried over from Phase 7:**
- Add-only for every file that existed before Phase 7 (start commit `8935afb`) and for the two files changed by `b27bad8`.
- Reuse existing code by importing it.
- New records go in their own record files. No file over 95 MB in any commit.
- At the end of every step: record check, git diff check, file-size check and the full test suite. Then stop and wait for approval.

**Naming:** every new file and folder carries `phase8`. Where the member named a location that already exists, the new files go there with a `phase8` prefix (P8-D01).

## 1. Decisions fixed now (P8-D…)

| ID | Decision | Alternative not taken |
|---|---|---|
| P8-D01 | **[Superseded by P8-D14 before any run.]** **Locations.** `reports/paper/` and `reports/paper/figures/` already exist from P-09 (18 tracked files, e.g. `fig4_dataset_soil_moisture.pdf`, `METHODS_AND_RESULTS.md`). They stay untouched. Phase 8 paper files go into the same folders with a `phase8_` prefix: `reports/paper/phase8_*.csv/.md`, `reports/paper/figures/phase8_*.pdf/.png`, `reports/paper/PHASE8_PAPER_NUMBERS.md`, `reports/paper/figures/phase8_captions.md`. The prefix is not a figure number; the rest of each file name is descriptive. | A new folder `reports/paper/phase8/` (also allowed; the prefix keeps the member's named folders) |
| P8-D02 | **Same outer test folds.** Every baseline uses `phase4.outer_folds(cfg, data, seed, purge=False)` with `configs/phase7.yaml`: 5 folds, 3-day groups, stratified on the target classes, the seed as `random_state`. The folds do not depend on the feature set. For every (sector, seed, fold) the baseline's test rows must equal the `te` of the matching Phase 7 record, or the run stops. | — |
| P8-D03 | **Persist-Last:** ŷ(t) = `soil_moisture` of row t in the published file. It is never missing in the five files; if it were, the run stops (no imputation). | — |
| P8-D04 | **Persist-24h:** ŷ(t) = the existing feature `sm_mean_24h` (`src/features/engineered.py`, the Phase 4 F1 cache). It is the mean of the soil-moisture readings in the 144 ten-minute slots of the regular time grid ending at t, row t included, with at least 3 readings (`min_readings_24h`). Note: the member's wording "previous 144 rows" is read as this existing feature, which includes row t. Where `sm_mean_24h` is missing (for example 39 of 9531 rows in sector 1), the prediction falls back to `soil_moisture(t)`. The number of fallback rows is reported per sector. | Exclude those rows (would change the test set); recompute a window ending at t − 1 (not the existing feature) |
| P8-D05 | **[Categorical inputs amended by P8-D13 before any run.]** **Ridge-Base (F0) and Ridge-Eng (F1 = F0 + engineered; `configs/features.yaml`).** A new wrapper, a scikit-learn `Pipeline`: `SimpleImputer(strategy="median")` → `StandardScaler()` → `Ridge(alpha, fit_intercept=True)`. Fitted on the training rows only, and on the inner training rows inside tuning. Inputs are the raw columns (`Xraw`, no forward fill). `quarter` and `day_period` stay integer codes, as for every other model, so they are standardised like any input. A column that is entirely missing in a training fold is dropped by the imputer (scikit-learn default); this is reported if it happens. | One-hot encoding of `quarter` and `day_period` (open question 1) |
| P8-D06 | **Ridge tuning.** Exhaustive grid alpha ∈ {10^−3, 10^−2.5, …, 10^3} (13 values). Inner CV = `phase4.inner_folds` (grouped, stratified, 3 folds, the outer seed). The objective is the mean inner MAE, as for every model. Ties go to the larger alpha. The inner MAE of every alpha is stored in the record. | Optuna with 30 trials (unnecessary for one parameter) |
| P8-D07 | **Purged Ridge (Ridge-Base-pg, Ridge-Eng-pg).** Same purge as PHASE7_PLAN §11–12: `phase7.strict_purge` with 143 rows on the outer training rows and inside every inner training fold. Sectors 1, 2, 4, 5 only; sector 3 is not estimable (P7-D26). | — |
| P8-D08 | **Where the baselines are evaluated.** <br>• Persist-Last and Persist-24h: seeds 42–46 and 47–51, all five sectors. They have no training step, so the purge does not change them. Their seeds 42–46 numbers are also the persistence numbers of the purged comparison (sectors 1, 2, 4, 5). <br>• Ridge-Base and Ridge-Eng: seeds 42–46, unpurged (all five sectors) and purged (sectors 1, 2, 4, 5). | — |
| P8-D09 | **Platform.** The baselines run on the laptop. They have no XGBoost and no randomness beyond the folds. Phase 7 models come from Kaggle records; comparisons use recorded predictions, so the platform only matters through those records (P7-D17 concerns XGBoost refits only). | Kaggle (not needed: estimated < 10 min in total) |
| P8-D10 | **Record files.** One file per run type, in the Phase 7 record format (key, sector, seed, fold, `te`, `p`, every metric, parameters, inner scores, environment, commit): `data/interim/phase8/persist/L0/tasks.jsonl` (500 records), `data/interim/phase8/ridge/L0/tasks.jsonl` (250), `data/interim/phase8/ridge_pg/L0/tasks.jsonl` (200). Each is expected well under 50 MB. They are force-added like the Phase 7 records, and the file-size check runs before every commit. | One file for all (larger, mixes protocols) |
| P8-D11 | **Metrics.** The record metric code `regression_and_class_metrics` (MAE, RMSE, R², F1-macro, accuracy, maximum absolute error, bias) per outer fold. Then the mean over folds per seed, then the mean ± SD over seeds per sector. This is the primary aggregation of Phase 7 (fold mean); the F1-macro definition does not change. | — |
| P8-D12 | **ENS everywhere** = 0.5 B + 0.5 E (fixed weights), recomputed from the member records with the record metric code (`phase7_confirm75.fold_rows`). ENS-pg = 0.5 B-pg + 0.5 E-pg. | — |

## 1a. Amendments made after checkpoint 8.0 and before any step 8.1 run (member, 2026-12-13)

| ID | Decision | Replaces |
|---|---|---|
| P8-D13 | **Ridge categorical inputs: one-hot.** `quarter` and `day_period` are one-hot encoded by a `OneHotEncoder(handle_unknown="ignore")` fitted on the training rows of the fold only. A category not seen in training gets all zeros in the test fold. Every other input is imputed with the training-fold median and standardised, as planned (a `ColumnTransformer` inside the pipeline, then `Ridge`). **Why:** integer codes would force a linear trend across quarters and day periods, which has no meaning. Both columns have no missing values in the five files; if one appears, the run stops. | P8-D05, categorical part (integer codes) |
| P8-D14 | **Paper-material locations:** new subfolders `reports/paper/phase8/` (tables, `PAPER_NUMBERS.md`) and `reports/paper/phase8/figures/` (figures, `captions.md`). File names inside are descriptive, without figure numbers and without a `phase8_` prefix. Every existing file under `reports/paper/` stays untouched. | P8-D01 |
| P8-D15 | **Clock-time experiment:** `REPORT.md` §6 is the source (confirmed). The evidence map of the comparison document `reports/academic_docs/01_Original_Paper_vs_Our_Best_Findings.docx` (Table 13, row "Selection-effect check; qualitative clock-time-target limitation") cites `REPORT.md` §11 for it. This is added to the items to fix before any push; the document is a pre-Phase 7 file and is not edited. | §2 note |
| P8-D16 | **Environment in every baseline record:** every Phase 8 record stores the Python version, the platform, the CPU count, the versions of every pinned package (`phase7.env_info`) and the code commit. The baselines run on the laptop, and the models ran on Kaggle. | P8-D10 (adds fields) |

Everything else in this plan is approved as written: the fold check, the Persist-24h fallback, the alpha grid, the confirmation table on seeds 47–51, the Ridge water response by refit, the SHAP refit check, and R left out.

## 1b. Decisions after checkpoint 8.1, recorded before anything below runs (member, 2026-12-13)

| ID | Decision |
|---|---|
| P8-D17 | **Framing of the paper material (step 8.2).** <br>• The **purged CV is the primary protocol**; conclusions are drawn from the purged results. <br>• Grouped-CV results are shown next to the purged ones in every main table, labelled "standard but optimistic", so the size of the inflation is visible. <br>• **Persist-24h is a main comparison**, with its own name and a neutral colour (grey; dashed where it is a line) in every figure. <br>• Sector 3 is reported under grouped CV only, marked "not estimable under the purge". |
| P8-D18 | **Amendment a: extended Ridge grid.** <br>• alpha ∈ {10^−3, 10^−2.5, …, 10^5} (17 values, same half-decade steps, same tie rule: the larger alpha). Both Ridge baselines are re-run with it, unpurged (seeds 42–46, sectors 1–5) and purged (sectors 1, 2, 4, 5; outer and inner purge), on the laptop. <br>• New configuration IDs: `Ridge-Base-ext`, `Ridge-Eng-ext`, `Ridge-Base-ext-pg`, `Ridge-Eng-ext-pg`. New record files: `data/interim/phase8/ridge_ext/` and `ridge_ext_pg/`. The step 8.1 records and tables (13-value grid) stay as they are. <br>• **Both grids are reported. The extended grid becomes the reported baseline:** "Ridge-Base" and "Ridge-Eng" in every later table and in the paper material mean the extended-grid runs. <br>• If alpha = 10^5 (the new upper edge) is chosen, that is reported; the grid is not extended again. <br>• **Why:** a wider grid can only make the baselines stronger, so it is the conservative choice. |
| P8-D19 | **Exploratory step 8.1b (proposed after seeing the 8.1 results; labelled exploratory everywhere).** <br>• **Model `E-res`** (paper name ET-Eng-M-Res24): ET-Eng-M trained on the residual target y − o(t); the prediction is o(t) + model output. o(t) = `sm_mean_24h(t)`, or `soil_moisture(t)` where it is missing (the Persist-24h fallback, P8-D04). Both columns are F1 inputs at time t, so o(t) uses no information after t. <br>• **Same as E** (Phase 7 config E): F1 features; monotone constraint +1 on `water_vol_to_24h` (scikit-learn `monotonic_cst`); ET search space; 30 Optuna TPE trials; inner objective = mean inner MAE on the moisture scale (after adding o back); same outer and inner folds and seeds. <br>• **Runs:** `E-res` unpurged, seeds 42–46, all five sectors (125 tasks). `E-res-pg` with the strict purge of PHASE7_PLAN §11–12 (outer and inner), sectors 1, 2, 4, 5 (100 tasks). On Kaggle with the Phase 7 runner. A new code zip goes in a new private dataset, committed before the run. <br>• **Records:** their own file, `data/interim/phase8/res/L0/tasks.jsonl`, registered as Phase 7 record file `res` so the merge, the record check and the readers use it. <br>• **Monotonicity:** o(t) does not depend on any water input, and the tree part is constrained, so the final prediction is non-decreasing in `water_vol_to_24h`. A unit test checks this on the final prediction. <br>• **Water check:** the seed-42 refits of `E-res` (unpurged) on Kaggle, with the step 7.2 method (refit must reproduce the record; 10–180 min × 1.1 L/min). It passes if the share of negative Δ is 0 % everywhere. `E-res-pg` is monotone by construction and covered by the unit test; it is not refitted. <br>• **Report:** every metric per sector (mean ± SD). The step 8.1 "beats" rule (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs) is applied to E-res vs Persist-24h and E-res vs E (unpurged), and E-res-pg vs Persist-24h and E-res-pg vs E-pg (purged). The water check is reported too. <br>• **Role:** whatever the result, it is reported. It does not replace E (ET-Eng-M) as the main model unless the member decides so after seeing it. |
| P8-D20 | **Persist-24h display:** its own name and a neutral grey colour (dashed where it is a line) in every figure (with P8-D17). |
| P8-D21 | **Fig. 5 values:** the comparison document's values (Excess 5.0 %, Saturation 4.9 %) are correct. The two wrong pre-Phase 7 files (`configs/audit.yaml`, `reports/tables/00_class_distribution_vs_paper.csv`) stay on the items-to-fix list. |

Run order: amendment a (laptop) first, then 8.1b (Kaggle). Stop when both are finished. Step 8.2 only after approval.

**Addition by the member (2026-12-13), recorded before any step 8.1b run and before any 8.1b result was seen:**

| ID | Decision |
|---|---|
| P8-D22 | **Framing: a self-contained study.** The paper material is a self-contained study of our own models. It makes **no comparison with any other study's results** (this extends the P8 §3 exclusions: no published values, no win/tie/loss counts, no "better than the paper" statements anywhere in the paper material). |
| P8-D23 | **Step 8.1b gets a second exploratory arm.** <br>• **Arm R24** = `E-res` / `E-res-pg` of P8-D19 (residual over the 24-h mean). <br>• **Arm RL** = configurations `E-RL` / `E-RL-pg`: target y − `soil_moisture(t)`, prediction = `soil_moisture(t)` + model output. **Existing code reused:** this is the Phase 4 Δ target (`target: delta` in `zoo.Candidate`: fit on y − soil_moisture, predict soil_moisture + output), which `phase7.MonoETCandidate` already inherits; no new model code. <br>• Everything else as for R24: F1 features; monotone constraint +1 on `water_vol_to_24h`; ET search space, 30 Optuna trials; strict purge outer and inner, sectors 1, 2, 4, 5, seeds 42–46; then unpurged, all five sectors, seeds 42–46. Records in the same `res` record file. A unit test checks that RL's final prediction stays monotone in water. <br>• Both arms run from the same commit. If Kaggle time is short, the purged runs of both arms go first. <br>• **Water check** for both arms (seed-42 refits of the unpurged runs, step 7.2 method). <br>• **Report** both arms side by side against Persist-24h, Persist-Last and ET-Eng-M (E; E-pg under the purge), with the step 8.1 "beats" rule (both directions against E) and the water check. Both arms are labelled exploratory. **Neither arm replaces ET-Eng-M as the main model** unless the member decides so after seeing the results. |

## 1c. Decisions after checkpoint 8.1b, recorded before anything below runs (member, 2026-12-13)

Recorded before any seeds 47–51 purged run, before the confirmation water check and before the observed irrigation response was computed.

| ID | Decision |
|---|---|
| P8-D24 | **Confirmation of arm R24 on fresh seeds (step 8.1c), and the main-model rule.** <br>• **Runs:** `E-res-pg` (arm R24) and `E-pg` (ET-Eng-M), purge outer and inner (143 rows, `phase7.strict_purge`), sectors 1, 2, 4, 5, **seeds 47–51**, folds 0–4, 30 Optuna trials: 2 × 4 × 5 × 5 = 200 tasks. **Code unchanged:** the private code dataset `farmguard-phase7-code-b47d790` (commit `b47d790`, the code of every 8.1b run), runner notebook with only the parameter cell set (custom chunk: CONFIGS, SECTORS, SEEDS). Persist-24h needs no run (its seeds 47–51 records exist, P8-D08). <br>• **Records** go into the `res` record file (same commit as the 8.1b records; no key exists elsewhere). The merge runs without `--expect` (no chunk for these tasks exists in `configs/phase7.yaml`, which stays unchanged); the analysis refuses to report unless exactly 25 records exist per configuration × sector, every one from commit `b47d790`. <br>• **Rule (decides the main model of the paper material):** R24 becomes the main model if, on seeds 47–51 under the purge, **(a)** its mean MAE over sectors 1, 2, 4, 5 is lower than that of `E-pg` **and** lower than that of Persist-24h, and **(b)** it passes the water check. Otherwise ET-Eng-M (E) stays the main model and R24 is reported in the exploratory section. <br>• **(a) computed as:** per sector, the mean over the 5 seeds of the mean MAE over the 5 folds (the 8.1b aggregation, `phase8_81b_fold_metrics.csv`); then the unweighted mean of the four sector values. Strict "lower", full precision, no rounding, no tolerance. <br>• **(b) water check:** seed-47 refits of all 20 `E-res-pg` sector–fold models from their recorded hyperparameters, **with the strict purge applied to the outer training rows exactly as in the run**; water added as in step 7.2 (+10, +30, +60, +120, +180 min at 1.1 L/min). Passes if every refit reproduces its recorded test predictions (max abs. difference ≤ 1e-6) **and** the share of rows with a negative predicted response is 0 % in every sector × amount cell. The same check is run for `E-pg` (reported, not part of the rule). The plausibility flags of P8-D25 are **not** part of (b). <br>• The refits run on the laptop: same package versions as the Kaggle records (only Python differs), and a test refit of `E-res` S2 seed 42 fold 0 reproduced its Kaggle record exactly (max abs. difference 0) before this decision was recorded. If any refit does not reproduce its record, the check is repeated on Kaggle from the same code and the laptop result is reported as not usable. <br>• **Also reported, not used by the rule:** the per-sector "beats" table on seeds 47–51 (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs): R24 vs Persist-24h, R24 vs E-pg, E-pg vs Persist-24h, E-pg vs R24; and every metric per sector. <br>• Missing or failed tasks: no rule outcome until they are re-run from the same code; reported. <br>• **Arm RL** stays in the exploratory section; no confirmation run. |
| P8-D25 | **Observed irrigation response: a plausibility check (descriptive; no training; not a validation of a causal effect).** <br>• **Data:** the Track R file of each sector (`phase7.get_data(cfg, s, "F1")["df"]`), all rows. Irrigation is recorded per row in `irrigation_duration_minutes`; `water_vol_to_24h`(t) = 1.1 L/min × the minutes in rows t … t+143 (checked: exact in all five sectors). <br>• **Event:** a maximal group of irrigation rows (minutes > 0) in which consecutive irrigation rows are at most 60 min apart (timestamps). **Event start t0** = its first row. <br>• **Event size:** V = `water_vol_to_24h`(t0), the litres in rows t0 … t0+143. This is the model's water input at t0 and includes any later event inside the same window (isolated events are too rare: 0–5 per sector have no other irrigation within 24 h before and after). <br>• **Observed change:** Δobs = `target_mean_24h`(t0) − `sm_mean_24h`(t0 − 1): the mean of the 144 rows from t0 on minus the mean of the 144 rows up to the row before the event. Events with either value missing, or t0 = 0, are dropped and counted. <br>• **Reference (drift without planned water):** rows t with `water_vol_to_24h`(t) = 0, Δref = `target_mean_24h`(t) − `sm_mean_24h`(t); reference = median Δref per sector, used only if at least 30 such rows have both values. <br>• **Observed effect** per sector and bin = median Δobs of the bin's events − reference (raw median Δobs if the sector has no usable reference; marked). <br>• **Bins of V (litres)** and the added volume they are compared with (+min × 1.1 L/min): (0, 22] ↔ +10 min (11 L); (22, 49.5] ↔ +30 min (33 L); (49.5, 99] ↔ +60 min (66 L); (99, 165] ↔ +120 min (132 L); (165, 231] ↔ +180 min (198 L); > 231 L reported, not compared. A bin is compared only if it holds at least 5 events; otherwise "too few events". <br>• **Predicted rise:** per sector and amount, the median of the predicted rises over all test rows of the seed-42 refits, unpurged (the water-check numbers): ET-Eng-M (E, `phase7_water_deltas.csv.gz`), R24 (E-res) and RL (E-RL) (`phase8_res_water_deltas.csv.gz`). Also shown: the median over rows with `water_vol_to_24h` = 0 only (the closest match to "event vs no water"), and the seed-47 purged refits of E-res-pg and E-pg from P8-D24 (all rows). <br>• **Flag** (per model × sector × compared bin, for the all-rows median and separately for the no-planned-water median): predicted rise > 2 × observed effect when the observed effect is > 0; "observed effect not positive" when it is ≤ 0 and the predicted rise is > 0. Every flag is listed. <br>• **Wording:** "plausibility check"; the observed change mixes the event with other irrigation in the same window, weather and the daily cycle. |
| P8-D26 | **Qualifiers in all paper material (step 8.2 and later).** <br>• **Message 1 (purge inflation):** the purge also removes training rows (72.9 % kept on average [62.5, 82.5]), so part of every rise may come from less training data. **Add:** the residual arms lose the same share of training rows, but their error rises only 22–30 %; this **suggests** that most of ET-Eng-M's 72 % rise comes from leakage rather than from less training data. Worded as an indication, not a proof. <br>• **Message 3 (Persist-24h vs the trees in S1, S4, S5 under the purge):** true for the step 8.1 models; the exploratory arms beat Persist-24h in S5. <br>• **Message 4 (the constraint costs almost no accuracy):** shown under the grouped CV only; no unconstrained model was run with the purge. <br>• **Message 5 (response to planned water):** learned from observational data, not validated as causal. |

Run order: the confirmation runs (Kaggle) and the irrigation-response check (laptop) are independent; then the confirmation water check (laptop). Stop when both are finished, with the rule outcome. Step 8.2 only after approval.

## 1d. Decisions after checkpoint 8.1c, recorded before any step 8.2 refit, table or figure (member, 2026-12-14)

| ID | Decision |
|---|---|
| P8-D27 | **Reproducibility of the step 8.1c Kaggle water re-check.** <br>• The exact kernel that produced the reported water tables (`farmguard-phase8-conf-water`, version 2, pulled back from Kaggle; cell sources identical to the pushed notebook) is saved as `notebooks/phase8_conf_water_kernel.ipynb`, with its Kaggle metadata (inputs and docker image) as `notebooks/phase8_conf_water_kernel-metadata.json`. It is `notebooks/phase7_runner.ipynb` with the parameter cell set (`CHUNK = 'conf_water'`, `EXPECTED_COMMIT = 84947fb…`) and run cell 5 replaced by the P8-D24 water check. Inputs: private datasets `farmguard-phase7-code-84947fb` (code zip of commit `84947fb`, SHA-256 `69e41976…`), `farmguard-phase8-conf-records` (the merged `res` record file, 650 records, SHA-256 `c57f6955…`, plus a marker file `CONF81C_RECORDS`) and the dataset. <br>• **Linux path fix.** The record paths are built as `out_dir / record_files[name]` = `data/interim/phase7/../phase8/res/L0/tasks.jsonl` (`phase7_store.record_files`). Windows resolves `..` by text, so the path exists on the laptop even without the folder `data/interim/phase7`. Linux resolves `..` through the file system, so the file "does not exist" when `data/interim/phase7` is missing. Version 1 therefore found 0 records and stopped before any refit (exit 1, nothing written). Version 2 creates the empty folder `data/interim/phase7` in run cell 5 before the call. **No repository code was changed**; the fix lives in the kernel only. <br>• To repeat the run: upload the two datasets above (private), push the saved notebook with the saved metadata (`kaggle kernels push`), download the output zip; the commands are in `PHASE8_README.md` (step 8.1c). |
| P8-D28 | **Framing of the paper material (replaces the "Main model" line of §3 Scope).** <br>• **Main model: ET-Eng-M-Res24** (configuration `E-res` / `E-res-pg`; arm R24), chosen by the P8-D24 rule. **ET-Eng-M** (`E` / `E-pg`) is the main comparison model and stands next to it in every main table. ENS stays in the main results table, labelled as the candidate selected by the pre-registered Phase 7 rule (post hoc, P7-D29). <br>• **Arm RL** (`E-RL` / `E-RL-pg`), paper name **ET-Eng-M-ResLast**: exploratory section only, with its seeds 42–46 results (purged and grouped CV) and the note "not confirmed on fresh seeds". <br>• **Order of results:** purged protocol first (seeds 42–46, then the confirmation on seeds 47–51), grouped CV next to it, labelled "standard but optimistic" (P8-D17). **New table:** the confirmation on purged seeds 47–51 for ET-Eng-M-Res24, ET-Eng-M and Persist-24h. The old confirmation table (grouped CV, seeds 47–51: XGB-Base-M, XGB-Eng-M, ET-Eng-M, ENS, Persist-Last, Persist-24h) stays, labelled grouped CV. <br>• **Caveats of ET-Eng-M-Res24**, stated wherever they apply: it was defined after the step 8.1 results and then confirmed on fresh seeds; its margin over Persist-24h is small (mean MAE 1.543 vs 1.603 on purged seeds 47–51) and under the "beats" rule it beats Persist-24h only in S5 there; under grouped CV ET-Eng-M is better in every sector; it has the lowest F1-macro of the three in S4; it is much more stable across seeds than ET-Eng-M in S1. <br>• **Key message 5** is replaced by the member's wording, used verbatim in all paper material: "The monotone constraint guarantees the direction of the response to planned irrigation. Its magnitude is not reliably identified from these observational data: under the purged protocol the models predict much smaller rises than those observed after irrigation events, while under grouped CV some predicted rises are several times larger (R24, sector 1, +180 min: 7.25 vs 1.47 % VWC observed). Using the predicted magnitude to choose irrigation volumes would require dedicated validation, for example controlled irrigation experiments." Followed by: the observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do not grow with volume, so they are a plausibility reference, not ground truth. <br>• **Limitations** gain this water-response finding; **future work** gains controlled irrigation experiments to measure the response directly. <br>• Everything else in §3 is unchanged (no comparison with other studies, no figures from other papers, descriptive file names, no figure numbers in images or file names, a captions file, Okabe–Ito palette, Persist-24h grey and dashed, the evidence map). Locations per P8-D14: `reports/paper/phase8/` and `reports/paper/phase8/figures/`. |
| P8-D29 | **Refits behind the step 8.2 tables and figures.** <br>• **No refit:** every metric, predicted vs observed, per-class F1 and the confusion matrices come from the recorded out-of-fold predictions (`p`, `te`). <br>• **Existing refits, already verified on Kaggle:** the water-response figure and table use the seed-42 refits of the unpurged models (`phase7_water_*`: A–F 25/25 each; `phase7_73_water_*`; `phase8_res_water_*`: E-res, E-RL 25/25 each) and the seed-47 purged refits of E-res-pg and E-pg (`phase8_conf_water_*`, Kaggle, 20/20 each), all with max \|refit − record\| = 0. <br>• **New refits (step 8.2):** <br>&nbsp;&nbsp;(1) **SHAP** of ET-Eng-M-Res24 and ET-Eng-M under the primary protocol: the seed-42 purged fold models of `E-res-pg` and `E-pg`, sectors 1, 2, 4, 5, folds 0–4 (40 refits, `src/evaluation/phase8_shap.py`), built with the strict purge on the outer training rows exactly as in the run. `shap.TreeExplainer` on the fitted Extra Trees, on up to 500 test rows per fold drawn without replacement with `numpy.random.default_rng(42)`; mean \|SHAP\| per feature per fold, then the mean over folds per sector, then the unweighted mean over the four sectors. For ET-Eng-M-Res24 the explained output is the tree part, i.e. the residual over o(t); this is stated in the caption. Time measured before this decision: about 7 s per 50 rows for the deepest trees, about 15–25 min in total with 4 workers. <br>&nbsp;&nbsp;(2) **Ridge water response** (table, P8 §3 item 6): seed-42 refits of Ridge-Base and Ridge-Eng (extended grid; recorded alpha), unpurged (sectors 1–5) and purged (sectors 1, 2, 4, 5; purge on the outer training rows), 90 refits, then the step 7.2 water amounts. <br>• **Acceptance:** a refit is used only if its test predictions equal the record exactly (max \|Δ\| ≤ 1e-9). Refits run on the laptop first. **If any refit of a configuration does not reproduce on the laptop, that configuration's refits are repeated on Kaggle from the same commit (kernel saved in `notebooks/`), the laptop result for it is not used, and the caption notes say so.** <br>• Persistence has no water input: "no water input", not "pass". |
| P8-D30 | **Per-class F1 and rare classes for the main model:** per-class F1 and row-normalised confusion matrices of ET-Eng-M-Res24 (purged, seeds 42–46, pooled over folds and seeds, with counts), ET-Eng-M (purged) as a second panel. The rare-class explanation is recomputed for the purged folds: for every (sector, class, seed, fold) where a class occurs in the test fold, the rows of that class in the purged outer training rows, from the data and the fold definitions. |

## 1e. Decisions after checkpoint 8.2, recorded before the check below is computed (member, 2026-12-14)

Phase 8 stays open only for changes requested while the paper is written. No new training runs unless the member asks.

| ID | Decision |
|---|---|
| P8-D31 | **SHAP caption and irrigation timing (descriptive; no training, no refit).** <br>• **SHAP figure:** both panels stay side by side in the main text. The caption gains one sentence: the left panel explains only the correction on top of the 24-h mean, which is why its scale is several times smaller, and the x-axes differ. The ratio is stated from `shap_importance.csv` (largest input and sum over all inputs). <br>• **Ridge stays in the water table only.** <br>• **Irrigation timing check, per sector, before any number is looked at:** Track R file of each sector (`phase7.get_data(cfg, s, "F1")["df"]`, all rows); events as in P8-D25 (`phase8_irrigation.events`). **Moisture before an event** = `soil_moisture`(t0 − 1), the last reading before the first irrigation row; secondary: `sm_mean_24h`(t0 − 1). **Comparison rows** = every row t with `irrigation_duration_minutes`(t) = 0 that is not the row t0 − 1 of an event, with `soil_moisture`(t) (secondary: `sm_mean_24h`(t)). Also reported: `soil_moisture`(t) of rows with `water_vol_to_24h` > 0 vs = 0, the contrast a model sees in its water input. Per sector: events used, medians, median difference, share of events whose moisture before the event is below the comparison median. No test statistics (rows are autocorrelated; descriptive only). <br>• **Rule:** a sector supports "irrigation events start at lower soil moisture than the rest of the rows" if, on the primary measure, the median before events is lower than the comparison median **and** more than 50 % of events start below the comparison median. The data support it if this holds in **at least 3 of the 5 sectors**. <br>• **If supported:** `PAPER_NUMBERS.md` gains a discussion point: Ridge's negative water responses are a **likely** example of what unconstrained models learn from observational irrigation data (when irrigation tends to be applied to dry soil, a naive model can learn that more water means drier soil), worded as a likely explanation, not a demonstrated one, with the sectors where the pattern holds and Ridge's negative shares. **If not supported:** the results say so and the point is left out. <br>• Code: `src/evaluation/phase8_irrigation_timing.py`; output `reports/tables/phase8_82_irrigation_timing.csv`. |
| P8-D32 | **After the P8-D31 results (member, 2026-12-14).** <br>• The in-season irrigation-timing comparison stays in `PHASE8_RESULTS.md` only, labelled post hoc; it does not go into the paper (computed after the pre-registered check failed, and it does not match where Ridge responds negatively). <br>• `PAPER_NUMBERS.md` gains one discussion point, matching the paper's discussion: a check fixed in advance (P8-D31) supported the drier-soil explanation in 1 of 5 sectors, so the cause of the wrong-signed water responses remains open; source `phase8_82_irrigation_timing.csv`. <br>• SHAP caption wording: "7–10 times smaller (9.7 for the largest input, 7.3 for the sum)", as in the paper text. <br>• No new runs. |

## 2. Step 8.1: baselines (laptop, < 10 min estimated)

### Runs
| run | configurations | sectors | seeds | protocol | records |
|---|---|---|---|---|---|
| persist | Persist-Last, Persist-24h | 1–5 | 42–46 and 47–51 | no training (identical under purge) | 2 × 5 × 10 × 5 = 500 |
| ridge | Ridge-Base, Ridge-Eng | 1–5 | 42–46 | unpurged | 2 × 5 × 5 × 5 = 250 |
| ridge_pg | Ridge-Base-pg, Ridge-Eng-pg | 1, 2, 4, 5 | 42–46 | purged, outer and inner (§11–12) | 2 × 4 × 5 × 5 = 200 |

The code and tests are committed before any run. Tests:
- the baseline test folds equal the Phase 7 record `te`;
- persistence uses row t only;
- the imputer and scaler are fitted on the training rows only (a test-row change must not change the fit);
- the purge is applied to the outer and the inner folds;
- the alpha grid and the tie rule.

### Decision rule (pre-registered)
- **"Beats":** a model beats a baseline in a sector if both hold:
  1. its mean MAE, the mean over seeds of the fold-mean MAE, is lower than the baseline's; and
  2. its fold MAE is lower in **at least 20 of the 25 seed–fold pairs** (same seed and fold = the same test rows; a tie counts as not lower).
- **Unpurged** (seeds 42–46, sectors 1–5): A, B, C, D, E, F and ENS against each of Persist-Last, Persist-24h, Ridge-Base, Ridge-Eng.
- **Purged** (seeds 42–46, sectors 1, 2, 4, 5): A-pg, B-pg, E-pg and ENS-pg against Persist-Last and Persist-24h (unchanged numbers) and against Ridge-Base-pg and Ridge-Eng-pg.
- **Secondary, labelled "confirmation"** (seeds 47–51, sectors 1–5): A, B, E and ENS against Persist-Last and Persist-24h. This is reported and does not change any result above.
- **No exclusion:** every sector is reported. A sector where E or ENS does not beat a baseline is reported as such.

### Outputs (`reports/tables/phase8_*.csv` + `.md`)
- `phase8_baselines_metrics`: every metric of every baseline per sector, mean ± SD over seeds, for each seed set and protocol. It also gives the Persist-24h fallback count per sector.
- `phase8_skill`: MAE skill against Persist-Last, `skill = 1 − MAE_model / MAE_Persist-Last` (sector means over seeds), per sector.
  - Unpurged: all models and the other baselines.
  - Purged: A-pg, B-pg, E-pg, ENS-pg, Ridge-*-pg; sectors 1, 2, 4, 5.
- `phase8_beats`: the pairwise table, model × baseline × sector, with both conditions shown (mean MAE of each; k of 25), unpurged, purged and confirmation.
- `phase8_ridge_alpha`: the chosen alpha per task (distribution per sector), and any imputer-dropped column.
- `phase8_persist_check`: Persist-Last on seeds 42–46 against the Track R persistence numbers of Phase 4 (`REPORT.md` §11), as a consistency check only. If they differ, the reason is reported and nothing is changed.
- `phase8_clocktime_summary.md`: from existing records only, the earlier Track M experiment, with its numbers copied from their source tables (no new run).
  - It used the true clock-time 24-h target and the chronological option-C split; the winner was not distinguishable from persistence.
  - **Note:** this experiment is reported in `REPORT.md` **§6** (verdict and results; §7 water response). `REPORT.md` §11 is the Track R Phase 4 study. The member's message cites §11; the summary uses §6 and names its sources, and the limitations entry says so.
- `reports/PHASE8_RESULTS.md`, `reports/PHASE8_REVIEW_PACKET.md`, `reports/PHASE8_README.md` (commands).

**STOP after 8.1.** Paper material is made only after the member approves 8.1, because the baseline results decide how the results are framed.

## 3. Step 8.2: paper-ready material (only after approval of 8.1)

### Scope
- The paper is a self-contained study: one public dataset, several algorithms, feature sets, a physical constraint (monotone in water), F1-oriented strategies, an ensemble, simple baselines, and two evaluation protocols (grouped CV and purged grouped CV).
- **Left out of every paper file:**
  - the published Table 3 values of Adamo et al. and every win / tie / loss count against them;
  - every figure from that paper and anything derived from one;
  - any statement about differences between that paper's data and the published files;
  - the reproduction configuration R (it exists only for the comparison with the paper).
- **Kept as citations only:**
  - the dataset (Mendeley Data, DOI 10.17632/c837v6p8ph, CC BY 4.0) as the data source;
  - the dataset paper, as the source of the target definition and the class thresholds.
- **Main model:** ET-Eng-M (E), with ENS next to it in every table (P7-D29, post hoc). Wherever ENS appears, the label says it was the candidate selected by the pre-registered rule.

### Names (used in every table and figure; mapping table in the evidence map)
| paper name | Phase 7/8 ID | description |
|---|---|---|
| XGB-Base-M | A | monotone XGBoost, base inputs (F0) |
| XGB-Eng-M | B | monotone XGBoost, base + engineered inputs (F1) |
| ET-Base | C | Extra Trees, F0 |
| ET-Eng | D (= D-rt, identical in 125/125 tasks) | Extra Trees, F1 |
| ET-Eng-M | E | monotone Extra Trees, F1 |
| XGB-Eng | F | XGBoost, F1 |
| ENS (ET-Eng-M + XGB-Eng-M) | ENS | 0.5 B + 0.5 E |
| ET-Eng-W | D-w | ET-Eng with class weights |
| ET-Eng-M-W | E-w | ET-Eng-M with class weights |
| ET-Eng-F1sel | D-f1sel | ET-Eng, F1-aware trial choice |
| ET-Eng-M-F1sel | E-f1sel | ET-Eng-M, F1-aware trial choice |
| Persist-Last, Persist-24h, Ridge-Base, Ridge-Eng | Phase 8 | baselines |

Purged results carry the suffix "(purged)", e.g. "ET-Eng-M (purged)".

### Tables (`reports/paper/phase8_*.csv` + `.md`)
1. **Dataset:** per sector, rows, period, crop and soil (from the dataset's README and data dictionary, cited), and the class shares of the target (thresholds from the dataset paper).
2. **Experimental design:** every configuration, with algorithm, features, constraint, weights and selection rule.
3. **Main results:** per sector and metric (mean ± SD), seeds 42–46, every configuration and baseline.
4. **Confirmation on seeds 47–51:** XGB-Base-M, XGB-Eng-M, ET-Eng-M, ENS, Persist-Last, Persist-24h.
5. **Ablation:** the feature effect and the algorithm effect (and the constraint effect) per sector and metric, from the seed-paired differences (`phase7_ablation_decomposition.csv` and its per-sector source).
6. **Water response:** the share of test rows in which more water lowers the prediction, per configuration, sector and added amount. The source is the existing Kaggle refits (seed 42; seed 47 for the 7.5 set).
   - Persistence has no water input, so the response is zero by construction; it is marked "no water input", not "pass".
   - Ridge models: the response is the sign of the fitted coefficient on `water_vol_to_24h`. It is measured by refitting the seed-42 Ridge models on the laptop (deterministic). The refits must reproduce the recorded predictions; then the same water amounts are applied (10–180 min × 1.1 L/min).
7. **Purged vs unpurged:** every configuration that has both (XGB-Base-M, XGB-Eng-M, ET-Eng-M, ENS, Ridge-Base, Ridge-Eng), sectors 1, 2, 4, 5.
8. **Per-class F1** for ET-Eng-M and ENS, with the class counts per fold and the rare-class explanation (no training rows of that class in the folds that test it; from `phase7_3a_rare_class_training.csv`, recomputed for ENS from records).
9. **Baselines:** skill scores and the pairwise "beats" table from 8.1.

### Figures (`reports/paper/figures/phase8_*.pdf` and `.png` at 300 dpi)
- **Format:**
  - readable at single-column width (about 89 mm, fonts ≥ 7 pt);
  - one fixed colour per configuration in every figure, from the Okabe–Ito colour-blind-safe palette (the mapping is in the captions file);
  - error bars are the SD over seeds;
  - no figure numbers inside images or in file names.
- **Captions:** one per figure in `reports/paper/figures/phase8_captions.md`.

1. Soil moisture over time per sector (published files; data overview).
2. MAE and R² per configuration and sector, with the baselines marked.
3. Feature effect vs algorithm effect.
4. Predicted change in soil moisture vs added irrigation, constrained vs unconstrained models (existing seed-42 water deltas).
5. Predicted vs observed for ET-Eng-M, out of fold: seed 42, where every row is predicted exactly once; one panel per sector.
6. Global SHAP importance for ET-Eng-M.
   - Refit the seed-42 outer-fold models on the laptop from the recorded hyperparameters. Extra Trees reproduces across platforms (P7-D17); a refit is accepted only if its test predictions equal the record (max |Δ| ≤ 1e-9).
   - `shap.TreeExplainer` on up to 500 test rows per fold, sampled with seed 42; mean |SHAP| per feature, averaged over folds, per sector and overall.
   - The time is estimated first; the member is warned if it exceeds 30 minutes.
7. Purged vs unpurged MAE per configuration and sector.
8. Per-class F1 and confusion matrices for ET-Eng-M (pooled over the outer folds of seeds 42–46, row-normalised, with counts).

### Numbers and methods file: `reports/paper/PHASE8_PAPER_NUMBERS.md`
- **Evidence map:** every number the paper uses, with its source file and row, plus the name-mapping table above.
- **Methods:**
  - library versions (`requirements.txt` and the Kaggle environment record);
  - search spaces (`src/models/zoo.py`);
  - 30 Optuna TPE trials;
  - 5 outer folds (3-day groups, stratified) and 3 inner folds;
  - seeds 42–46 and 47–51;
  - target `target_mean_24h` (mean of rows t … t+143 of the published file);
  - the five classes and their thresholds;
  - F1-macro (classes present in the true or predicted labels; fold mean, then seed mean);
  - the purge (143 rows each side, outer and inner);
  - the water-response test.
- **Limitations:**
  - cross-validation estimates only (no held-out test set in this protocol);
  - the purged numbers;
  - sector 3 not estimable under the purge;
  - rare classes with no training rows in the folds that test them;
  - the clock-time target with the chronological split, where the models were not distinguishable from persistence (`REPORT.md` §6);
  - the irrigation-decision layer is not built;
  - the F1-macro definition choices (macro over present classes; fold mean vs pooled, P7-D09).

**STOP after 8.2.**

## 4. New files (all add-only; nothing existing is edited except Phase 7/8 files)
| step | file | content |
|---|---|---|
| 8.0 | `reports/PHASE8_PLAN.md` | this plan |
| 8.0 | `src/evaluation/phase7_close.py`, `reports/tables/phase7_close_e_ens.csv/.md` | Phase 7 closing table (Phase 7 files) |
| 8.1 | `configs/phase8.yaml` | grids, seeds, record paths, baseline names (no magic numbers in code) |
| 8.1 | `src/models/phase8_baselines.py` | persistence, the Ridge wrapper, the runner, the record writer |
| 8.1 | `src/evaluation/phase8_baselines.py` | 8.1 tables (metrics, skill, beats, alpha, persistence check, clock-time summary) |
| 8.1 | `tests/test_phase8_baselines.py` | the tests listed in §2 |
| 8.1 | `data/interim/phase8/{persist,ridge,ridge_pg}/L0/tasks.jsonl` (+ `pred/*.npz` if written) | records |
| 8.1 | `reports/tables/phase8_*.csv/.md` | 8.1 tables |
| 8.1 | `reports/PHASE8_RESULTS.md`, `reports/PHASE8_REVIEW_PACKET.md`, `reports/PHASE8_README.md`, `reports/PHASE8_DECISIONS.md` (if a new decision is needed) | write-up and commands |
| 8.2 | `src/evaluation/phase8_paper.py`, `src/viz/phase8_figures.py`, `tests/test_phase8_paper.py` | paper tables and figures |
| 8.2 | `reports/paper/phase8_*.csv/.md`, `reports/paper/figures/phase8_*.pdf/.png`, `reports/paper/figures/phase8_captions.md`, `reports/paper/PHASE8_PAPER_NUMBERS.md` | paper material |

## 5. Open questions for the member (answered 2026-12-13; see §1a)
1. **Ridge categorical inputs:** keep `quarter` and `day_period` as standardised integer codes (P8-D05, as specified), or one-hot encode them (fixed category lists, no leakage)?
2. **The clock-time summary** cites `REPORT.md` §6, not §11 (see §2). Confirm.
3. **The file locations** of P8-D01 (`phase8_` prefix inside the existing `reports/paper/` folders). Confirm.
