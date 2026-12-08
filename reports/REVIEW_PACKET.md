# REVIEW PACKET

## One-page summary (final, tag `v1.0-adamo-comparison`)

**Project.** FarmGuard-IS (AquaGuard Egypt), ML component. The task was to reproduce, and then try to beat under a fair comparison, the 24-h soil-moisture model of Adamo et al. (2026), *Smart Agricultural Technology* 15, 102558, on the paper's own public greenhouse dataset (5 sectors, 2025).

**Verdict (R-37).** Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

**What the work contributes.**
1. **An approximate reproduction of Table 3** under the paper's protocol. R² is within 8 % in 4 of 5 sectors. 19 of the 20 paper values fall within our range of fold scores.
2. **A corrected evaluation** (Track M): the true 24-h target, fault-cleaned data and a chronological split with 24-h gaps. The ladder shows why the published accuracy does not carry over: pooled MAE for Adamo vs persistence goes from 1.516 vs 3.349 (L0) to 3.863 vs 3.030 (L3, validation).
3. **A fair, staged comparison** of 61 configurations, selected on validation only, followed by one guarded test run.
4. **A measured water-response finding.** Water planned for the first 12 h of the 24-h window has no detectable effect on moisture at t + 24 h. Only the last 12 h matter, with decay times of 0.8–6.4 h.

**Key numbers** (in-season test, MAE in % VWC, unweighted mean over the 5 sectors):

| Model | MAE | − persistence, 95 % CI |
|---|---|---|
| M1 lasso-Δ F0 (winner, best MILP-embeddable) | 4.112 | +0.155 [−0.230, +0.312], not distinguishable |
| M2 lasso-Δ F2 (best deployable) | 4.450 | +0.493 [+0.023, +0.629], worse |
| M3 LightGBM-mono-Δ (best decision-usable) | 4.338 | +0.381 [+0.023, +0.566], worse |
| M4 Adamo-type XGBoost, tuned, with water timing (best Adamo) | 6.346 | +2.388 [+1.679, +2.772], worse |
| M5 persistence | 3.958 | — |
| M6 hybrid v2 (reported, no role) | 4.220 | +0.262 [−0.182, +0.459], not distinguishable |
| R0 Adamo reproduction (Phase 1 test) | 6.895 | +2.938 [+2.159, +3.337], worse |

- Wilcoxon: with 5 sectors the smallest possible p is 0.0625, so the verdict rests on the 24-h block bootstrap. That bootstrap draws on 78 independent test days in total, 7–30 per sector.
- Pooled-row weighting (sensitivity analysis): same verdict. Winner − best Adamo = −0.793 [−1.066, −0.488]; winner − persistence = +0.007 [−0.128, +0.068].
- Dry-down test: persistence beats every model.

**What can and cannot be claimed.**
- *Can:* the paper's method loses to "no change" on the true 24-h target, and our winner beats the paper's method by a clear margin. That margin comes from persistence, which the winner essentially is.
- *Cannot:* that any model beats persistence, or that any accurate model can decide irrigation. The accurate models (M1, M2) ignore water. The water-usable ones (M3, M6) are not more accurate than persistence.
- *KPI* (proposal: RMSE < 3 % VWC; real, public greenhouse dataset): **not met** by the winner (5.954) or by persistence (5.946) in season. Persistence meets it only on the flat dry-down (1.748).

**Integrity.**
- Rules were committed before the runs they govern: Stage C in `b30ffcd`; Phase 3 in `c1afa05` and `657adc2`. The single test run is `454ef8a`.
- `test_log.csv` holds 152 rows (12 `phase1_adamo` and 140 `phase3`); no test evaluation was added at Checkpoint 3 or after it.
- Every number reproduces from tag `v1.0-adamo-comparison` with `python -m src.run_phase3` (README).

**Housekeeping.**
- The paper PDF was never tracked. The dataset is CC BY 4.0, and attribution is in `data/README.md`; its authors and DOI are still placeholders in our copy.
- **Nothing has been pushed** (waiting for "push approved").
- No new modelling phase without approval.

---

## R-51: finals launched as one chained job (2026-12-08)

R-51 and its implementation D-48 were committed in `1b38258` before any code changed.

**Code:** new stages `robust_first`, `robust_top2`, `finals_chain`, and the L0-final ranking (`phase4_final_rank.csv`, D-48); `l1_first: [et, level, F1]` in the config. Two new tests: ranking and tie-break, refusal on an incomplete L0, step-3 selection, step-1 task list. 33 tests pass.

### Estimated time per step
- **Basis:** `phase4_finals_estimate.csv`; 30 trials, 4 workers, safety cap 524 s.
- **Uncertainty:** ±30 %.
- **L1 timings:** taken from L0. Purged training sets are smaller, so L1 should take slightly less.

| Step | Work | Tasks | Estimate |
|---|---|---|---|
| 1 | L1: ET-level-F1 + reproduction | 250 | ≈ 2.1 h |
| 2 | L0: 5 finalists + reproduction + persistence | 875 | ≈ 10.1 h |
| 3 | L1: the L0-final top 2 minus ET | 125 per configuration | if RF (L0-final rank 2, as in the screen): ≈ 6.1 h; HGB-mono ≈ 0.7 h; XGB ≈ 0.9 h; LightGBM ≈ 0.3 h; if ET drops out of the top 2, two configurations (at most RF + XGB ≈ 7.0 h) |
| **Total** | | | **≈ 18.3 h** if step 3 = RF; range ≈ 12.5–19.2 h |

### Commands
- **Progress** (from any PowerShell window in the project folder):
  ```
  .\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage status --of finals_chain
  Get-Content data\interim\phase4\finals_chain.log -Tail 10
  Get-Content data\interim\phase4\L1\progress.log -Tail 5 -Wait    # step 1 / step 3 (use L0 for step 2)
  ```
- **Resume** after a stop, crash or reboot; finished tasks and steps are skipped:
  ```
  .\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage finals_chain
  ```
- **Stop:** `Stop-Process -Id <PID shown by status>`.
- **Output:**
  - The job's console output goes to `data\interim\phase4\finals_chain_stdout.log`.
  - When the chain log says `CHAIN DONE`, open a new session: `--stage tables`, then CHECKPOINT 4b.

---

## Checkpoint 4a: screen + R-50 re-screen finished, top 5 proposed, finals not started (2026-12-08)

D-47 approved by the member. No finals task has run. No Phase 3 file and no test_log row was read or written.

### What I did
- **Screen:** 1,700 / 1,700 tasks, finished 7 Dec 23:52.
- **R-50 re-screen** of ET-level-F1 and RF-level-F1:
  - 50 / 50 tasks, 4 workers, finished 8 Dec 03:33 after 33.1 min.
  - **0 re-screen tasks stopped at the cap**; every task ran its full 10 trials (50/50 per sector).
  - 10 results.csv rows, level `rescreen`.
- **Ranking:** `--stage rank` → `phase4_screen_rank.csv`, `phase4_finalists.csv`.
- **Tables:** `--stage tables` → `phase4_screen.{csv,md}`, `phase4_screen_capped.csv`, `phase4_repro_check.csv`, plus the new 4a extras `phase4_4a_top5_margins.csv` and `phase4_4a_xgb_decomposition.csv`.
- **Reproduction check:** the Phase 4 reproduction equals Phase 1 (max |difference| 8.9e-16 in MAE).
- **Finals estimate:** `--stage estimate` → `phase4_finals_estimate{,_summary}.csv`.
- **Safety cap:** `final_safety_cap_s: 524` set in `configs/phase4.yaml` = 5 × the longest trial, 104.73 s, rounded up (D-47(3)).
- **Fix:** `df_to_markdown` (`src/data/audit.py`) now escapes `|` inside cells. Configuration names such as `et | level | F1` had been splitting the columns of the markdown tables. Only rendering changes; no number changes.
- 31 tests pass.

### Re-screen outcome (R-50)

| Configuration | Screen score (capped) | Re-screen score (full 10 trials) | Rank before → after |
|---|---|---|---|
| ET-level-F1 | 1.213 (6 tasks stopped at 7–8 trials) | **1.213, identical** | 1 → 1 |
| RF-level-F1 | 1.479 (20 tasks stopped at 3 trials) | **1.461** | 3 → 2 |

- **Why ET is identical (checked, not a cache error).**
  - Optuna's `TPESampler(seed=…)` uses its default 10 random start-up trials, so all 10 screening trials are seeded random draws, and the first 7–8 are the same in both runs.
  - In all 6 capped ET tasks the selected hyperparameters are identical in screen and re-screen. Trials 8–10 never beat the earlier best.
- **Top 5 for the finals** (`phase4_finalists.csv`):
  1. ET-level-F1
  2. RF-level-F1
  3. HGB-mono-level-F1
  4. XGB-level-F1
  5. LightGBM-level-F1
- 5th place = 1.485, so the R-50 band ends at 1.10 × 1.485 = 1.634.
- **Labelled "under-tuned in screening"** (capped, outside the band). Trials run are the mean per outer fold, out of 10:

| Rank | Configuration | Mean MAE | Capped tasks | Trials run |
|---|---|---|---|---|
| 15 | ET-Δ-F1 | 1.815 | 6 | 9.64 |
| 17 | RF-Δ-F1 | 1.836 | 20 | 4.40 |
| 19 | MLP-Δ-F1 | 1.919 | 18 | 8.64 |
| 23 | RF-level-F0 | 2.071 | 20 | 6.40 |
| 26 | MLP-Δ-F0 | 2.112 | 15 | 7.60 |
| 34 | RF-Δ-F0 | 2.213 | 20 | 5.52 |
| 35 | SVR-level-F1 | 2.214 | 15 | 6.92 |
| 38 | SVR-Δ-F1 | 2.308 | 15 | 6.80 |
| 40 | MLP-level-F0 | 2.357 | 5 | 9.52 |
| 50 | SVR-level-F0 | 2.684 | 15 | 7.12 |
| 53 | SVR-Δ-F0 | 2.899 | 15 | 7.88 |

### (1) Per-sector L0 margin of the top 5 against the reproduction [phase4_4a_top5_margins]

All values come from the screening level: L0 protocol, outer seed 42 only, 10 trials. They are indicative; the 5-seed finals decide.
- Δ = finalist MAE − reproduction MAE (% VWC), on the same outer folds; negative means the finalist is better.
- Reproduction MAE: S1 1.103 · S2 0.774 · S3 4.511 · S4 1.668 · S5 2.037 (mean 2.019).
- Persistence: mean 5.183.

| Rank | Configuration | Δ S1 | Δ S2 | Δ S3 | Δ S4 | Δ S5 | Mean Δ | Δ% range | Sectors better |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ET-level-F1 | −0.466 | −0.258 | −2.047 | −0.409 | −0.850 | −0.806 | −24 % to −45 % | 5 |
| 2 | RF-level-F1 | −0.471 | −0.290 | −1.136 | −0.328 | −0.567 | −0.558 | −20 % to −43 % | 5 |
| 3 | HGB-mono-level-F1 | −0.402 | −0.213 | −1.366 | −0.340 | −0.417 | −0.548 | −20 % to −36 % | 5 |
| 4 | XGB-level-F1 | −0.366 | −0.228 | −1.213 | −0.390 | −0.495 | −0.538 | −23 % to −33 % | 5 |
| 5 | LightGBM-level-F1 | −0.224 | −0.195 | −1.250 | −0.410 | −0.587 | −0.533 | −20 % to −29 % | 5 |

### (2) Flag: every top configuration uses F1, so the L1 purged check is decisive
- **The top 15 configurations all use F1.** The best F0 configuration is ET-level-F0 at rank 16 (1.827, against the reproduction's 2.019).
- **Why L0 cannot settle this.** Under L0, test rows sit beside training rows from the same days (3-day groups, random fold assignment). F1's lagged moisture and rolling windows describe the same stretch of the series that those neighbouring training rows cover. Part of F1's advantage may therefore be the CV leak, not real generalisation.
- **What L1 does.** L1 (D-43) purges every training row whose information interval overlaps a test row's. For F1 that interval starts at t − 26 h, so the purge covers the **feature windows as well as the target window**.
- **Consequence.** L1 is the decisive test of whether the F1 advantage is real. An advantage that holds under L0 but shrinks under L1 points to the leak.
- **Context.** On Track M (leak-free, chronological), persistence was not beaten (R-37).

### (3) XGBoost-F1 (finalist 4): the gain comes from the features, not the algorithm [phase4_4a_xgb_decomposition]

The reproduction is itself XGBoost on F0 (A-05), so the gain splits into a tuning step and a feature step:

| Step | Mean MAE | Change |
|---|---|---|
| Reproduction (XGB, F0, defaults + monotone) | 2.019 | — |
| XGB-level-F0, tuned | 2.006 | −0.013 (tuning; per sector between −0.174 and +0.109) |
| XGB-level-F1, tuned | 1.480 | −0.525 (F1 features; better in all 5 sectors) |

About 98 % of XGB-F1's gain over the reproduction comes from the F1 features. Because that gain is a feature effect, it carries the same L1 caveat as (2).

### Finals time estimate (R-50): 18.3 h, above the 14-h limit, so here are the options
- **Basis.**
  - The trial-count budget is 30 trials, with no binding cap and 4 workers.
  - Per-trial times are measured: re-screen timings for ET and RF, and screen timings × 0.56 (the measured 4-vs-7-worker ratio) for the others.
  - These times include the refit, so they lean conservative. TPE may also pick costlier settings over 30 trials than over 10 random ones, so read the estimate as ±30 %.
  - More workers would not help: 7 workers run each trial 1.8× slower, which gives the same throughput as 4.

| | L0 (top 5 + references) | L1 (purged) | Total |
|---|---|---|---|
| CPU-h by finalist, L0 | ET 8.3 · **RF 24.6** · HGB-mono 2.6 · XGB 3.5 · LGBM 1.35 | | |
| **As specified** (L1 = top 2: ET, RF) | 10.1 h | 8.2 h | **18.3 h** |

RF costs about two thirds of the total: 24.6 CPU-h at L0, and the same again at L1.

| Option | What changes | Total | Cost |
|---|---|---|---|
| **A (recommended)** | Nothing. Run L0 (≈ 10.1 h) and L1 (≈ 8.2 h) as **two separate standalone runs**, e.g. on two nights. Each is resumable and under 14 h | 18.3 h | Wall time only; no rule changes |
| B | L1 for the top 1 (ET) + reproduction only | 12.2 h | Amends R-49 again. The decisive F1 check (2) then covers only one F1 model and one algorithm family |
| C | L1 for ET + HGB-mono (the next non-RF finalist) instead of ET + RF | 12.8 h | Still two F1 models, from bagging and boosting. Changes the "top 2" rule to a cost-based choice, which must be disclosed |

I do not propose fewer seeds for RF (that breaks "better in all 5 seeds"), a smaller RF search space (that breaks the equal budget), or dropping RF (that overturns the R-50 outcome).

### Anything suspicious
- **The L0 margins are large:** 20–45 % better than the reproduction in every sector, for every F1 configuration. Phase 1 showed L0 rewards leakage, so I treat these margins as *not yet evidence*. See (2); L1 decides.
- **ET's identical re-screen score** was checked and explained above.

### Commands
```
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage rescreen   # done (resumable)
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage rank
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage tables
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage estimate
```

### Open questions for the reviewer
1. Finals schedule: option A, B or C?
2. Approve the top 5 as listed?
3. Approve the safety cap of 524 s?

### What I plan next (after approval)
- Start `--stage final` (L0) as a standalone process; then `--stage robust` (L1) according to the chosen option.
- Give the member the start, progress-check and resume commands.

---

## R-48 / R-49 carried out; Phase 4 screen running (2026-12-07)

R-48 and R-49 were committed in `b84cd74` before anything else was done.

### R-48: dataset version, outcome (a)
- The record lists **Version 1** (6 Sept 2026) and **Version 2** (14 Sept 2026). Their file lists were read through Mendeley Data's public API.
- The two versions have the same 31 files, with the same file IDs, download URLs and SHA-256. Both were downloaded to `data/external/mendeley_v{1,2}/`, which is gitignored and never committed.
  - Version 1's files were downloaded.
  - Version 2's files are local copies, because they are the same stored objects.
  - Every SHA-256 was verified [phase4_dataset_download_log].
- **Our copy is byte-identical to both versions** for all 31 files [phase4_dataset_manifest]. Row-level comparison of the files used in modelling (5 preprocessed, 5 merged, the events file): identical bytes, 0 rows added or removed, 0 changed values [phase4_dataset_rowdiff].
  - Our copy has one extra file, `inspecting.ipynb`, which is not in the record and not used by us.
- The "Version: 1.0" label sits inside the README, and that README is itself identical in both record versions, so it does not identify the version. Disclosed in REPORT §2.
- **The dataset version therefore cannot explain the R-22 gaps** (e.g. S3 MAE 5.231 vs 3.69). Those remain attributed to details the paper does not state.
- `data/README.md`:
  - **Contributors** are filled from the record's public metadata: Tommaso Adamo, Lucio Colizzi, Giovanni Dimauro, Emanuela Guerriero, Nunzia Lomonte, with affiliations. The record's own README still has the placeholder, so the source is stated.
  - **"How to cite" stays TODO.** Neither the README (a placeholder) nor the metadata contains citation text, and I did not compose one.
- Commands: `python -m src.data.compare_versions --config configs/dataset_versions.yaml --step manifest | download | rows`.

### R-49: how the long stages now run (D-46)
- **Unit of work.** One task = one (configuration, sector, seed, outer fold), with the same folds, trials, caps and seeds as designed. The parent process appends each finished task to `data/interim/phase4/<level>/tasks.jsonl` (flush + fsync) and the fold's predictions to `pred/<key>.npz`.
- **Restart and safety.** A restart skips finished tasks. A lock file prevents two runs of the same stage. `progress.log` gets one line per task.
- **L1 scope.** `robust_top_k: 2`: L1 covers the top 2 finalists and the reproduction.
- **Tests.** Two new tests cover resuming (a truncated last line is ignored, finished tasks are not re-run) and the task list (1,700 screen tasks, unique keys). 30 tests pass.
- **Instructions for the member** are in README, "Running a long Phase 4 stage":
  - start: `.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage screen`
  - progress: `... --stage status --of screen`, or `Get-Content data\interim\phase4\screen\progress.log -Tail 5 -Wait`
  - resume: the same start command.

### Screen run log
- **21:08, first start.** Stopped after 9 s with 0 tasks done. The cause was a race: parallel workers built the same F1 feature cache, and one read a half-written file. Fixed in `2c18261`: the parent builds the caches before starting the workers, and writes them atomically. The two possibly-corrupt caches were deleted and rebuilt.
- **21:09, restart.** Started as a process detached from the Claude session (WMI `Win32_Process.Create`), with output in `data/interim/phase4/screen/stdout.log`.
- **Observed speed.** The slowest tasks run first (RF on F1, S4) and take about 300 s each, against the pilot's 130 s. This laptop has 4 physical cores (8 threads), so 7 parallel jobs give much less than the 5.25 effective cores the pilot assumed. **Corrected estimate (21:27, 28 of 1,700 tasks done in 17.8 min).** The first RF tasks run 1.9–2.3× slower per task than the pilot. Applying that factor to the pilot's 817 CPU-min, spread over 7 jobs, gives a screen of **about 3.7–4.5 h**, ending around 00:50–01:40 on 8 Dec, instead of 2.6 h. The trials and caps are unchanged (R-49). The same factor applied to the finals gives about 4.5–14 h for L0, so the finals need a fresh estimate at Checkpoint 4a. Free RAM during the RF tasks was about 1 GB of 15.8 GB.

---

## Phase 4 preparation: stopped before the long run (2026-12-07)

**Status.** The close-out notes are done. R-42 … R-47 and the Phase 4 design (D-39 … D-44) were committed in `5dc1d0f` before any Phase 4 code ran. The Phase 4 code, config, tests and a timing-only pilot are committed in the commit that adds this section. **No Phase 4 score has been computed**: no screening, no finals, nothing in `results.csv`. I stopped for two reasons, both required by your instructions:
1. the dataset version labels differ (R-41 note);
2. the run is far longer than 30 minutes (rule 9).

### 1. Dataset version (R-41 note): the labels differ

| | Our copy | Public record | Paper |
|---|---|---|---|
| Version | README says "Version: 1.0" | **Version 2** | not stated |
| Date | "publication date 07/08/2026", which is the paper's *received* date | published 14 Sept 2026 | — |
| DOI | placeholder | 10.17632/c837v6p8ph.2 | `10.17632/c837v6p8ph`, no version (data-availability statement, p. 16; dataset described in Sec. 4.1, pp. 7–8) |
| Rows per sector (10-min grid) | 33,259 | 33,259 | not stated |
| Irrigation/fertigation events | 789 | 789 | not stated |

- **Reading.** Our copy's *content* matches the V2 description (row and event counts), but its *label* says 1.0, and its date suggests the files were prepared for submission. The two may be the same data with an old README, or V2 may contain corrections our copy lacks. I cannot tell without the V2 files.
- **Why it matters.** If the paper's authors trained on an earlier V1 that differs from our files, this could explain part of the R-22 reproduction gaps (S3 MAE 5.231 vs 3.69; S2 0.765 vs 0.60).
- **Not downloaded.** Per your instruction, nothing was downloaded.

### 2. Time estimate (pilot, timing only)
- **How it was measured.** The pilot ran on the largest sector (S4, 12,676 rows). For each of the 66 configurations it timed one outer fold: 2 random trials over the 3 inner folds, plus 1 refit. It then scaled the result to all sectors (×3.71 rows) and 5 outer folds, and assumed 7 parallel jobs at 75 % efficiency.
- **Outputs.** `reports/tables/phase4_pilot_timing.csv` and `phase4_pilot_log.txt`. No score was printed or saved.

| Stage | Work | Wall time (estimate) |
|---|---|---|
| Screen (D-41) | 66 configs × 5 sectors, seed 42, 10 trials, cap 120 s | **≈ 2.6 h** |
| Final L0 | top 5 × 5 seeds × 5 sectors, 30 trials, cap 300 s | **≈ 2.5 h** (finalists of median cost) to **≈ 7.5 h** (the 5 slowest: RF, SVR) |
| Final L1 (R-46) | same, purged CV | about the same as L0 |
| **Total** | | **≈ 7.6 h to ≈ 17.7 h** |

- **Which end of the range is likely.** The finalists decide where the total lands. Tree ensembles and SVR on F1 cost the most: RF takes 27–29 s per trial on S4.
- **Uncertainty.** TPE may choose costlier settings than the random pilot trials, so treat the range as ±30 %.
- **Cheaper option.** Halving the caps (screen 60 s, final 150 s) gives ≈ 2.1 h + 2 × (2.5 h to 3.9 h), a total of ≈ 7 h to ≈ 10 h. The cost is that slow models get fewer trials than the 30 set in R-44, which would be disclosed. This changes the budget, so it needs your approval.

### What I need from you
1. **Dataset version:** run Phase 4 on our copy as it is, with the version mismatch disclosed in the Phase 4 report? Or may I download the V2 files from the Mendeley record (DOI 10.17632/c837v6p8ph.2) into a new folder and compare them file by file before running?
2. **Budget:** approve the long run (≈ 7.6 h to ≈ 17.7 h) as specified in D-41, or the cheaper caps?

### Commands
- Pilot: `python -m src.models.phase4 --config configs/phase4.yaml --stage pilot`.
- After approval: `--stage screen`, `--stage final`, `--stage robust`, `--stage tables`.

---

## Checkpoint 3 review fixes (R-35 … R-41), reporting only (2026-12-07)

No retraining and no new test evaluation. Every new number comes from `data/processed/phase3_test_predictions.csv` or from train + validation rows. R-35 … R-41 and the new definitions D-35 … D-38 were committed (`4a84e2d`) **before** the new numbers were computed.

### What I did
- **R-35:** the correction note under R-30 is kept. The reference label stays "trained on train + validation, A-22".
- **R-36:**
  - Added the Wilcoxon sentence to REPORT §5 and §6.3, and to DEFENSE_NOTES Q6.
  - Added the block counts (D-35) [phase3_bootstrap_blocks]. Independent 24-h windows in the in-season test: S1 10, S2 22, S3 30, S4 7, S5 9. Blocks drawn per resample, mean: 8.8 / 17.8 / 26.4 / 7.8 / 9.6.
- **R-37:** the three verdict sentences replace the old headline in REPORT §1 and §6.3, in this packet and in DEFENSE_NOTES. New defence Q7, "Your model beats Adamo only because persistence does?", is answered: yes; the contribution is the corrected evaluation.
- **R-38:** added the pooled-row weighting to `compare` (D-36). It uses the same block draws, and the original columns are unchanged (checked with `DataFrame.equals`). It is reported in REPORT §6.4 as a labelled sensitivity analysis.
  - The verdict is unchanged.
  - M2 and M3 move from "worse than persistence" to "not distinguishable".
  - M4's gain over R0 loses significance.
- **R-39:** `src/evaluation/water_check_refit.py` (D-37) checks the saved Phase 3 models. It reads train / gap / validation rows only; a new test, `test_refit_water_check_reads_no_test_rows`, enforces this.
  - The only status change is **M2 in S3, fail → pass** (rise 0.751). M2 still fails in S1 (0.160) and S4.
  - **No pair is flagged "implausible."** For M6 in S5 the response is 0.083 per L (window) and 0.336 per L (last-hour pulse), below the largest measured bounds of 0.199 and 0.530. Both bounds are S3's.
  - The cause of M6's S5 response is **"unexplained"**. The training-row slope is 0.018 per weighted litre, against a = 0.412 [phase3_m6_s5_cause].
  - Model cards now show the Phase 2 and post-refit results side by side, with a per-sector summary.
- **R-40:** KPI table (D-38) [phase3_kpi]. In season, neither the winner nor persistence meets RMSE < 3 % VWC; REPORT §6.5 and the model cards say so.
- **R-41:**
  - Wrote `data/README.md`: title, licence link, Open-Meteo/ERA5 credit, and the list of our changes.
  - **Authors and DOI are not stated in our copy** (placeholders), so the file says so instead of inventing them.
  - Corrected R-34 and README.md: **our copy of the dataset has no `LICENSE.txt`** (nor `CITATION.cff` or `file_manifest.csv`), although its README lists them. The licence comes from the README text only.
  - Tagged the final commit `v1.0-adamo-comparison`; REPORT.md cites the tag at the top.

### Git history check (R-41)
- `git log --all -- p2irre.pdf`: **empty**. The paper was never committed; it is in `.gitignore`.
- No PDF other than our own figures (`reports/figures/*.pdf`) has ever been in the history.
- The original dataset folder was never committed (0 history entries; `.gitignore`).
- Tracked files (`git ls-files`, before this commit: 297) fall into these groups:
  - our code, configs, tests and reports;
  - our models;
  - derived data in `data/processed` and `data/splits` (CC BY 4.0 derivatives, attributed in `data/README.md`).
- The reports quote numbers and short passages from the paper, with page references. No figure, table image or text block from the paper is copied.
- **No non-CC third-party file is tracked.**
- The remote `origin` exists; **nothing has been pushed**.

### Commands
```
.\.venv\Scripts\python.exe -m src.evaluation.phase3_analysis --config configs/phase3.yaml --stage analyse
.\.venv\Scripts\python.exe -m src.evaluation.water_check_refit --config configs/phase3.yaml
.\.venv\Scripts\python.exe -m src.models.model_cards --config configs/phase3.yaml
```
`python -m src.run_phase3` runs all of them; the test run itself is skipped by the guard. Tests: `python -m pytest tests`, 25 passed.

### New tables
- `phase3_bootstrap_blocks.csv`
- `phase3_kpi.csv`
- `phase3_water_check_refit.csv`
- `phase3_m6_s5_cause.csv`
- `phase3_level_by_split.csv` (Checkpoint 3)
- pooled-row columns in `phase3_comparisons.csv`

### Open questions for the reviewer
1. **R-39 flag vs expectation.** R-39 said the flag "applies to M6 in S5". Under the rule as written, M6 in S5 is **not** flagged, because the cap is the most responsive sector (S3, a soilless pot). Its 0.336 per L pulse response is about three times S5's own upper bound (0.113), and S5's lag 0–12 h effect is significantly negative. I applied the rule literally and reported this.
   - Should the flag instead compare with **the sector's own** upper bound? That would be a reporting change only.
2. **Dataset credit.** Before any public push, the author list and DOI must come from the published Mendeley Data record. Do you have them, or should the credit line cite the paper only?

### Plan
None. Waiting for "push approved" or further instructions.

---

## Checkpoint 3: final evaluation, one test run (2026-12-07)

Full write-up: **[reports/REPORT.md](REPORT.md)**, the thesis chapter with the 10 sections of R-33.
- Defense notes: [reports/DEFENSE_NOTES.md](DEFENSE_NOTES.md).
- Figure map: [reports/FIGURE_MAP.md](FIGURE_MAP.md).
- Model cards: `models/<name>-v1.0/model_card.md`.

Every test number comes from `data/processed/phase3_test_predictions.csv`, saved by the single run, through the tables `reports/tables/phase3_*`. `reports/test_log.csv` holds 152 rows: 12 `phase1_adamo` and 140 `phase3`.

### Verdict (R-29)
- **(a)** The winner (lasso-delta-F0, M1) is **better than the best Adamo model** (M4, "Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's method we could build") on the in-season test set:
  - MAE difference −2.234 % VWC, block-bootstrap 95 % CI [−2.611, −1.762];
  - Wilcoxon p = 0.188;
  - lower MAE in 4 of 5 sectors.
- **(b)** The winner is **not distinguishable from persistence**:
  - MAE difference +0.155 % VWC, 95 % CI [−0.230, +0.312];
  - Wilcoxon p = 0.625;
  - lower MAE in 1 of 5 sectors.
- **Verdict (R-37 wording):** Our best model is significantly more accurate than the strongest Adamo-type model (MAE −2.23 % VWC, 95 % CI [−2.61, −1.76], 4 of 5 sectors). It is not distinguishable from persistence (+0.16, CI [−0.23, +0.31]). The pre-set success criterion (beat both) is therefore not met.

### What I did
- **Recorded R-30 … R-34** in DECISIONS.md and CLAUDE.md.
- **Wrote the Phase 3 rules D-30 … D-33 and committed them before any Phase 3 code ran on test** (`c1afa05`).
- **Wrote the Phase 3 code with a `--rehearsal` mode.** The rehearsal runs the identical code train → validation, logs nothing and saves no models. It reproduced all 30 Phase 2 validation MAE cells exactly.
- **The rehearsal exposed one flaw in D-31, fixed before the test as D-34** (`657adc2`):
  - 144-row bootstrap blocks covered the whole S1–S3 evaluation sets, so those sectors added no variance to the CI.
  - Blocks are now 24-h time windows.
- **The rehearsal also found an analysis bug**, fixed before the test: the confusion matrix used class names where the data hold integer codes.
- **Ran the single test run** (`454ef8a`, 48 s):
  - six models (M1–M6) retrained on train + validation with frozen hyperparameters and the A-22 rule (24-h gap);
  - M3 and M4 over seeds 42–46;
  - predictions, permutation importance, SHAP, the Fig. 6 sensitivity and the model files all saved in that run.
- **Computed every metric, CI, test and figure afterwards from the saved files.** No re-prediction.
  - Re-running `phase3_analysis --stage analyse` reproduces every table byte for byte (checked with md5 after adding the level table below).
- **Model cards** for all 6 models (`src/models/model_cards.py`):
  - The lasso-Δ card says plainly that in S3–S5 the model is persistence plus a constant drift (+0.934 / +0.080 / −0.093), and that deciding irrigation amounts is out of scope because its water weight is zero.
  - Every card gives the water-check status per sector: pass / fail / borderline / cannot be checked.
- **Wrote the reports:**
  - FIGURE_MAP.md (Table 3, Fig. 5, Fig. 6 and Fig. 7 mapped to our files);
  - REPORT.md;
  - DEFENSE_NOTES.md (the 5 required questions plus 7 more);
  - README rows for Phase 3 and the data licence.
- **Added `level_by_split`** to the analysis (`tables/phase3_level_by_split.csv`): the mean moisture per split, read from data only.
  - It explains the S2 over-prediction: mean moisture is 49.45 in training and 39.51 in test.
  - It explains the S3 level-model failure: 84.72 in training, 59.29 in validation, 87.92 in test.
- **Tests:** `pytest tests`, 23 passed (results below).

### Commands
```
.\.venv\Scripts\python.exe -m src.run_phase3 --config configs/phase3.yaml
```
- This skips the test run, because it is already logged and the guard refuses a second one.
- It then regenerates every table, figure and model card from the saved files.
- The individual steps are:
  - `python -m src.models.phase3 [--rehearsal]`
  - `python -m src.evaluation.phase3_analysis --stage analyse|learning [--rehearsal]`
  - `python -m src.models.model_cards`

### Key tables
In-season test MAE (% VWC) [phase3_results]:

| Model | S1 | S2 | S3 | S4 | S5 | Mean (primary) | Pooled-sample MAE |
|---|---|---|---|---|---|---|---|
| M1 lasso-delta-F0 (winner, best MILP) | 7.054 | 5.690 | 2.776 | 2.881 | 2.159 | 4.112 | 3.052 |
| M2 lasso-delta-F2 (best deployable) | 7.249 | 6.277 | 3.685 | 2.881 | 2.159 | 4.450 | 3.148 |
| M3 lgbm-mono-delta-F0 (best decision-usable) | 6.568 | 7.325 | 2.994 | 2.559 | 2.245 | 4.338 | 3.011 |
| M4 adamo-type-xgb-timing (best Adamo) | 6.800 | 7.753 | 11.618 | 3.155 | 2.403 | 6.346 | 3.845 |
| M5 persistence | 8.720 | 3.308 | 2.776 | 2.845 | 2.140 | 3.958 | 3.045 |
| M6 hybrid-v2 (reported, no role) | 6.571 | 6.729 | 2.961 | 2.702 | 2.136 | 4.220 | 2.994 |
| R0 Adamo reproduction (Phase 1 test) | 7.761 | 8.414 | 12.925 | 3.005 | 2.372 | 6.895 | 3.955 |

Comparisons on the in-season test set (difference x − y; 95 % CI) [phase3_comparisons]:

| Comparison | MAE difference | 95 % CI | Result |
|---|---|---|---|
| M1 − M4 (R-29 a) | −2.234 | [−2.611, −1.762] | better |
| M1 − M5 (R-29 b) | +0.155 | [−0.230, +0.312] | not distinguishable |
| M1 − R0 (reference) | −2.783 | [−3.231, −2.210] | better |
| M2 − M5 | +0.493 | [+0.023, +0.629] | worse |
| M3 − M5 | +0.381 | [+0.023, +0.566] | worse |
| M4 − M5 | +2.388 | [+1.679, +2.772] | worse |
| M6 − M5 | +0.262 | [−0.182, +0.459] | not distinguishable |
| M4 − R0 | −0.549 | [−0.759, −0.282] | better |

Dry-down test (robustness only): persistence has a mean MAE of 1.112 and **every model is worse than it**. M1: 9.219; M4: 26.065.

Indicative comparison with Table 3 (p. 11), MAE S1–S5:

| Source | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Paper | 1.71 | 0.60 | 3.69 | 2.07 | 2.08 |
| M1 | 7.054 | 5.690 | 2.776 | 2.881 | 2.159 |

The full table, with R², F1-macro and Accuracy, is in `phase3_results.md`.

### New figures (`reports/figures/`, PNG 300 dpi + PDF)
- `phase3_pred_vs_actual`
- `phase3_timeseries` (lines broken at gaps > 3 h)
- `phase3_residuals`
- `phase3_mae_per_sector`
- `phase3_comparison_ci` (bars with bootstrap error bars)
- `phase3_confusion`
- `phase3_class_distribution` (paper Fig. 5)
- `phase3_sensitivity` (Fig. 6)
- `phase3_shap` (Fig. 7)
- `phase3_permutation_importance`
- `phase3_learning_curve` (validation)

### Deviations and new assumptions since Checkpoint 2.5
- **D-34** (before the test): bootstrap blocks are 24-h time windows instead of 144 rows. Reason above.
- **Correction to R-30.** R-30 says the reproduction's test numbers come from a model "trained on the training split only". In fact the Phase 1 test model was trained on **train + validation** (A-22, `ladder.run_test`), the same rows as the Phase 3 models.
  - It differs only in being the fixed Phase 1 run: paper-default hyperparameters, seed 42.
  - The reference comparison is labelled accordingly, and a correction note sits under R-30 in DECISIONS.md.
  - **Please confirm this label.**
- **D-32 borderline status.** Only one case is borderline: R0 in S1 (rise 0.495 against a threshold of 0.5), shown as "borderline (fail)". Roles are unaffected; they are frozen.

### Suspicious or noteworthy
- **The ranking depends on sector weighting.** On the pooled-sample MAE (dominated by S4 and S5, 1,927 of 2,367 rows), M6 (2.994) and M3 (3.011) are ahead of persistence (3.045) and M1 (3.052). The primary metric (unweighted sector mean, R-13) was fixed before the runs, so the verdict stands. The report states this.
- **M1 and persistence tie exactly in S3** (2.776119). This is genuine: moisture readings are integers, M1 is persistence + 0.934 there, and the signed errors split 67 / 67 around that shift.
- **M6's S5 sensitivity is implausible.** A 60-min pulse in the last hour gives +8.07 % VWC, although no water effect is detectable in S5. It is reported in REPORT §7.
- **M2's water weight changed after the refit.** On train + validation, M2 has a positive water weight in S3 (+1.559, standardised) and S1 (+0.234). Its water-check status on the card is the Phase 2 check (training-split fit, D-32), which fails. I did not re-check it on the refit, because that would need predictions on new inputs beyond what the single run saved.
- **No test result looks too good.** The best model is no better than persistence.

### R-34 (licence)
- The dataset README and `LICENSE.txt` state CC BY 4.0, which allows redistribution of derived files with attribution. Attribution has been added to README.md.
- The dataset README's contributor and DOI fields are placeholders, so the citation uses the paper.
- A git remote exists (`origin`). **Nothing has been pushed.**

### Open questions for the reviewer
1. Confirm the corrected R0 label (R-30 correction above).
2. Is the M2 water-check status fine as it is (the Phase 2 check), or should the Phase 3 refit be checked too? That check would be validation-period only and would not use the test set.
3. Before any push: may `data/processed` (derived from CC BY 4.0 data) go to the public remote with the attribution as written?

### Plan
Nothing further is planned without instructions. The test set has been used once, so no model will be changed or re-evaluated on it.

---

## Checkpoint 2.5: bounded Stage C, fourth role, Phase 3 list, validation only (2026-12-07)

Full write-up: **[reports/PHASE2_REPORT.md](PHASE2_REPORT.md) §8–13**. Numbers come from `reports/tables/phase2_stageC`, `phase2_water_lags`, `phase2_water_check`, `phase2_comparison_ABC` and `phase2_phase3_list`. These are generated from `reports/results.csv` (210 new rows, level `P2-C`). **The test set was not touched.** `test_log.csv` still holds only the 12 Phase-1 rows.

### What I did
- **Recorded R-24 … R-29** in DECISIONS.md and updated CLAUDE.md (rule 13 → R-29, Stage C, the fourth role, Checkpoint 2.5, the Phase 3 guard, the R-29 verdict format).
- **Wrote the full Stage C design** as D-22 … D-28 and A-23 … A-25, then **committed it before any Stage C code or run** (`b30ffcd`). The code followed in `8253f2e`.
- **C1 water timing:**
  - Built `water_vol_0_12h`, `water_vol_12_24h` and hourly `wh_00 … wh_23` from the same grid litres as `water_vol_to_24h`. Tests check that they sum to it exactly and use bins t+1 … t+144 only.
  - Ran lasso-Δ (F0_wt, F1_wt), XGBoost-Δ with monotone constraints on both windows (F0_wt, F1_wt), the Adamo-type XGBoost (F0_wt) and `hybrid_wt`.
- **C2 hybrid v2:**
  - Estimated the measured response per litre by lag from training-period episodes and fitted an exponential decay (figure `phase2_response_curve.png`).
  - effective_water = Σ_k wh_k·exp(−(23.5 − k)/T). `a` ∈ [0, 1] was tuned with g by Optuna on the inner training folds. No hand-set scale.
- **C3:** `mlp_ts` = the MLP with a StandardScaler on the target. The old MLP rows are logged as bug **B-01** in the new `reports/BUG_LOG.md`, labelled "superseded (bug B-01)" and kept out of ranking.
- **C4:** XGBoost-Δ on F1, 50 trials.
- **Run time:** Stage C took 6.4 min for 50 tasks (estimated 8–12 min). The water check took 1.5 min.
- **R-25 water check** run on all 59 configurations (A + B + C). Then the D-28 replacement rule was applied mechanically.

### Commands
```
.\.venv\Scripts\python.exe -m src.features.water_timing --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m src.evaluation.water_effect --config configs/phase2.yaml --stage lags
.\.venv\Scripts\python.exe -m src.models.phase2 --config configs/phase2.yaml --stage C
.\.venv\Scripts\python.exe -m src.evaluation.water_check --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m src.models.phase2_final --config configs/phase2.yaml
```
`python -m src.run_phase2` now runs Phase 2 and Stage C end to end (cached). Tests: `python -m pytest tests`, 21 passed.

### Stage C results [phase2_stageC]

| Configuration | Score | Sectors > 0 | Change vs counterpart | Water check |
|---|---|---|---|---|
| lasso Δ F0_wt (C1) | 0.037 | 2 | 0.000 vs lasso Δ F0 | fail |
| lasso Δ F1_wt (C1) | 0.029 | 2 | −0.006 vs lasso Δ F1 | fail |
| xgb_mono Δ F0_wt (C1) | −0.002 | 3 | +0.044 vs xgb_mono Δ F0 | fail |
| xgb Δ F1 (C4, added after Checkpoint 2 review) | −0.025 | 3 | +0.011 vs xgb Δ F0 | fail |
| xgb_mono Δ F1_wt (C1) | −0.048 | 3 | −0.002 vs xgb_mono Δ F0 | fail |
| hybrid_v2 Δ F0_h (C2) | −0.059 | 3 | +0.522 vs hybrid v1 | pass |
| xgb_mono level F0_wt (C1, best Adamo with timing) | −0.228 | 2 | +0.042 vs xgb_mono level F0 | fail |
| mlp_ts level F0 (C3) | −0.362 | 0 | +2.260 vs MLP B-01 | pass |
| mlp_ts Δ F0 (C3) | −0.396 | 0 | −0.209 vs MLP B-01 | fail |
| hybrid_wt Δ F0_wt (C1) | −0.551 | 2 | +0.029 vs hybrid v1 | pass |

### Measured response by lag [phase2_water_lags]
- Water in the **second half** of the 24-h window (lag 0–12 h to the target) has a significant positive effect in S1–S4.
- Water in the **first half** (lag 12–24 h) has no significant effect in any sector. `water_vol_0_12h` is therefore "cannot be checked" everywhere.
- S5 shows no positive effect at any lag.

### Roles after the replacement rule (R-24, R-25; D-28, D-29) [phase2_phase3_list]

| Role | Selected | Score | Decision |
|---|---|---|---|
| Overall winner | lasso Δ F0, per sector | 0.037 | kept (Stage C best +0.000) |
| Best MILP-embeddable | lasso Δ F0, per sector | 0.037 | kept |
| Best deployable | lasso Δ F2, per sector | 0.004 | kept (no Stage C qualifier) |
| **Best decision-usable** | **lgbm_mono Δ F0, per sector** | −0.051 | kept against hybrid_v2 (−0.059). **Not better than persistence** |
| Best Adamo | **xgb_mono level F0_wt** (Adamo-type XGBoost with water timing) | −0.228 | **replaced** (+0.042 ≥ 0.01) |

**Phase 3 list (R-28):**
1. lasso Δ F0
2. lasso Δ F2
3. lgbm_mono Δ F0
4. xgb_mono level F0_wt
5. persistence

Each is evaluated once in-season and once on the dry-down test. The Adamo reproduction reuses its Phase 1 test numbers.

### R-26 fairness note
- **L0 target (paper's), in-season R²:**
  - persistence: −3.008 / −0.687 / −1.317 / −0.572 / −1.365;
  - Adamo: 0.111 / 0.501 / 0.575 / 0.480 / 0.548.
  - So Adamo has real skill on the paper's target and loses to persistence only on the true 24-h point target.
- **L3 (Track M, validation) in-season R²:**
  - persistence: −0.421 / −0.711 / 0.413 / 0.353 / 0.514;
  - Adamo reproduction: 0.137 / −1.166 / −0.141 / 0.269 / 0.587.

Sources: results.csv, L0 `cv_oof_pooled` / L3 `val`, `in_season`.

### R-27 confirmations
1. **Input standardisation.** Every linear, ridge, lasso, polynomial-ridge, SVR, kNN, MLP / mlp_ts and hybrid-ridge model is built through `_scaled` in `src/models/zoo.py`: median `SimpleImputer` → `StandardScaler` → estimator. The polynomial model has a second scaler after the expansion.
   - The pipeline is fitted inside `Candidate.fit`, which only ever receives training rows: inner-fold training rows during tuning (`phase2.tune`), the training split at refit (`phase2.run_task`).
   - Validation rows are only transformed.
   - The past-only carry-forward (D-19) is not fitted; it uses earlier rows only.
   - `mlp_ts` also standardises its target on the same training rows.
2. **S3 was not left out of the selection score.** Its training split has 267 rows, 51 distinct days and 42 events seen by the rows (50 events start inside its time window), well above the 7-day rule [phase2_low_data_check]. All five sectors are tuned and scored.

### Deviations and new assumptions since Checkpoint 2
- **A-23:** the lag-window baseline is the pre-episode level, not the 6-h trend.
- **A-24:** one exponential response shape; the pooled shape is used for S2 and S5.
- **A-25:** "significantly > 0" = bootstrap CI lower bound > 0.
- **hybrid_wt** is the C1 hybrid, with its two coefficients fixed from the training lag-window effects (the v1 logic). Hybrid v2 is the separate C2 model.

### Anything suspicious
- **The winner did not change, and lasso Δ F0_wt is identical to lasso Δ F0.** The penalty zeroes the water windows exactly as it zeroed the 24-h total. Nothing about this is too good; it confirms that the lasso is persistence plus drift and mean reversion.
- **mlp_ts Δ got worse after the fix** (−0.396 vs −0.187). Same search space and budget; I report it as is.
- **Adamo reproduction:** fails the water check in S1 by 0.01 % VWC (PDP rise 0.49 against the 0.5 threshold).
- **lgbm_mono and hgb_mono pass with the 24-h total.** Their monotone constraint forces a non-negative slope, while §8 shows timing matters. Passing is therefore necessary, not sufficient (PHASE2_REPORT §10).

### Possible causes of S5's missing water effect (R-25)
1. **Low flow rate:** 0.4 L/min, median episode 6.4 L, below the probe's resolution.
2. **Probe placement:** possibly outside the wetted bulb or deeper than a short episode wets (not stated in the paper).
3. **Faulty-reading rows:** sawtooth and below-floor readings may leave residual drift.
4. **Daily cycle:** S5's daily moisture swing is larger than the expected rise.

### Open questions for the reviewer
- **Q1.** The best-Adamo role moved to `xgb_mono | level | F0_wt` under the replacement rule. That is the paper's model with our water-timing inputs. Should Phase 3 condition (3), "comparison with the paper's value", still refer to the reproduction (Phase 1 test numbers)? My plan is yes.
- **Q2.** The decision-usable model, lgbm_mono Δ, uses the 24-h total. Hybrid v2 uses the timing and passes in 4 sectors instead of 3, but scores 0.009 lower, so the rule keeps lgbm_mono. I will keep it unless you say otherwise.
- **Q3.** The Phase 3 guard: I plan a single tag `phase3_final` that allows exactly one run. That run evaluates all five Phase 3 models on both test sets and writes everything to test_log.csv in one call; any later call is refused.

### What I plan next (after approval)
Phase 3, exactly once:
1. Retrain the five listed models on train + validation.
2. Evaluate each in-season and on the dry-down test.
3. Write the R-29 two-sentence verdicts (block-bootstrap CI, Wilcoxon, sectors won), the figures, the model cards, REPORT.md and DEFENSE_NOTES.md.

---

## Checkpoint 2: algorithm comparison on Track M, validation only (2026-12-07)

Full write-up: **[reports/PHASE2_REPORT.md](PHASE2_REPORT.md)**. Every number below is copied from `reports/tables/phase2_*`, which are generated from `reports/results.csv` (535 rows `P2-A`, 80 rows `P2-B`). **The test set was not touched:** `test_log.csv` still holds only the 12 Phase-1 Adamo rows.

### Answers to R-23
- **Monotone constraint: specified by the paper, not added by us.**
  - p. 10, §4.4.1: "Crucially, for the XGBoost model, we enforced monotonic constraints on `water_vol_to_T̄`, the empirical proxy of the decidable variable w_s. This ensures that increasing w_s strictly non-decreases the predicted soil moisture."
  - So no new assumption is needed, and the reproduction keeps it.
  - The unconstrained XGBoost is already reported as a diagnostic in the Phase-1 water PDP (`phase1_water_pdp.*`).
- **Second test run: a deliberate guard check, not a retry.**
  - The single command that ran the test (`... --stage test > data/interim/test_log_run.txt`) was followed, in the same shell line, by a second call labelled `--- guard check (must refuse):`. Its only purpose was to prove that the guard refuses.
  - The guard is the first statement of `run_test`, before any data is read. The call exited with "Refusing: a 'phase1_adamo' test evaluation is already in …test_log.csv".
  - `test_log.csv`: **12 rows, all `phase_tag = phase1_adamo`, `model = adamo_xgb`, one timestamp (2026-12-07T15:23:23)**. 6 rows are in-season test (5 sectors + all) and 6 are dry-down.
  - In future I will test the guard on a temporary copy of the log rather than the real one.
- **Persistence's in-season R², next to Adamo's** [phase1_r2_season], now also in PHASE1_REPORT §5:

| Level | Model | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|
| L0 (published target) | Adamo | 0.111 | 0.501 | 0.575 | 0.480 | 0.548 |
| L0 | persistence | −3.008 | −0.687 | −1.317 | −0.572 | −1.365 |
| L2 (true 24-h target) | Adamo | −0.147 | 0.073 | 0.695 | 0.340 | 0.562 |
| L2 | persistence | −0.543 | −0.292 | 0.717 | 0.234 | 0.438 |

  At L2, persistence still wins on MAE while Adamo has the higher in-season R² in S1, S2, S4 and S5: persistence is exact on the many unchanged rows, while Adamo makes fewer large errors.
- **R-22 done.** `phase1_reproduction.md` now compares each Table-3 value with the mean ± std of the 5 seed-level CV means (fold-averaged), and the result is called an *approximate reproduction*.
  - Gaps above 10 %: MAE in S1 (−30.3 %), S2 (+27.4 %), S3 (+41.8 %) and S4 (−14.8 %); R² in S3 (−21.6 %); F1 in S3 (−11.6 %) and S4 (−21.1 %).
  - Secondary note: 19 of 20 paper values lie inside our fold range.

### What was done
- Recorded R-12 … R-23 in DECISIONS.md and updated CLAUDE.md: rule 13, the R-16 / R-19 / R-21 candidates, the R-13 / R-14 / R-15 / R-17 tuning and selection rules, R-20 / R-12, and the R-18 verdict rule.
- **Fixed every Phase-2 rule before any Phase-2 result:**
  - D-14: metric and selection;
  - D-15: inner CV;
  - D-16: water-effect windows, chosen from the event-response figure before computing;
  - D-17: water-response column and flag;
  - D-18: hybrid;
  - D-19: missing values;
  - D-20: F1 / F2 engineered features.
  
  The conservative fixed hyperparameters (R-14) were written in `configs/phase2.yaml` before the low-data check.
- **R-14 low-data check:** every sector has at least 51 distinct training days (S3: 51), so all are tuned and all count in the score.
- **R-20:** event-aligned response figure and the per-sector water-effect estimate with bootstrap CI.
- **Stage A** (33 configurations × 5 sectors + persistence + Adamo; 20 trials). The pilot estimated 7.8 min; it ran in 9.6 min.
- **Stage B** (top 4 × {F1, F2, F2+EC} per sector + pooled F1; 50 trials). Estimated 12–15 min; it ran in 4.9 min.
- Water response of the finalists, the three selections (D-21), and the coefficient inspection of the linear winners.
- **Tests: 17 pass.** The new tests check that the engineered features use no future values, that the inner folds keep the 24-h gap, and that Phase 2 never loads test rows.

### Commands to reproduce
```powershell
.\.venv\Scripts\python.exe -m src.run_phase2 --config configs/phase2.yaml   # all of Phase 2 (~15 min; cached tasks resume)
.\.venv\Scripts\python.exe -m src.models.phase2 --config configs/phase2.yaml --stage tables   # rebuild tables from the cache/logs
.\.venv\Scripts\python.exe -m src.evaluation.inspect_linear --config configs/phase2.yaml
.\.venv\Scripts\python.exe -m pytest tests
```

### Key tables

**R-20 water effect** (train + validation episodes; % VWC per litre, median and bootstrap 95 % CI) [phase2_water_effect]:

| Sector | Median effect | 95 % CI | Episodes used |
|---|---|---|---|
| S1 | 0.080 | [0.029, 0.276] | 27 |
| S2 | 0.058 | [−0.012, 0.342] | 22 |
| S3 | 0.223 | [0.119, 0.530] | 19 |
| S4 | 0.070 | [0.023, 0.160] | 69 |
| S5 | −0.008 | [−0.205, 0.113] | 49 |

Training-period values, used for the hybrid's a: 0.079, 0.091, 0.179, 0.097 and −0.045 (clipped to 0).

**Comparison, top of the table** [phase2_comparison]. Validation MAE in % VWC. Score = mean skill vs persistence (R-13):

| Rank | Configuration | Score | Sectors > 0 | MAE S1 / S2 / S3 / S4 / S5 | MILP | Deployable | Water response |
|---|---|---|---|---|---|---|---|
| 1 | lasso, Δ, F0, per-sector | **0.037** | 2 | 7.294 / 4.821 / 9.294 / 1.722 / 2.168 | yes | no | flat in S1–S5 |
| 2 | lasso, Δ, F1, per-sector | 0.035 | 2 | 7.305 / 4.819 / 9.379 / 1.722 / 2.168 | yes | no | flat in S1–S5 |
| 3 | lasso, Δ, F1, pooled | 0.024 | 4 | 7.341 / 5.105 / 11.032 / 1.586 / 1.947 | yes | no | flat in S1–S5 |
| 4 | ridge, Δ, F0, per-sector | 0.008 | 3 | 7.696 / 5.370 / 9.691 / 1.784 / 1.986 | yes | no | flat in S1–S5 |
| 5 | lasso, Δ, F2, per-sector | 0.004 | 1 | 7.379 / 5.634 / 9.353 / 1.722 / 2.168 | yes | **yes** | flat in S1–S5 |
| 6 | lasso, Δ, F2+EC, per-sector | 0.001 | 1 | 7.374 / 5.729 / 9.353 / 1.722 / 2.168 | yes | with EC probe | flat in S1–S5 |
| 7 | persistence | 0 | 0 | 7.803 / 5.583 / 9.240 / 1.715 / 2.151 | yes | yes | flat (by construction) |
| 8 | kNN, Δ, F2+EC, per-sector | −0.000 | 4 | 7.289 / 5.334 / 9.055 / 1.620 / 2.551 | no | with EC probe | flat in S1–S5 |
| 12 | XGBoost, Δ, F0 (best tree) | −0.037 | 2 | 7.049 / 6.272 / 10.599 / 1.799 / 2.067 | yes | no | not checked (not a finalist) |
| 43 | XGBoost monotone, level, F0 tuned = **best Adamo (R-18)** | −0.270 | 2 | 7.212 / 6.634 / 15.738 / 2.652 / 2.122 | yes | no | flat in S1, S5 |
| 47 | Adamo reproduction | −0.290 | 1 | 7.014 / 7.416 / 15.850 / 2.282 / 2.536 | yes | no | flat in S1, S3, S5 |

The full table has 51 configurations; it also gives RMSE, R², F1, Accuracy, max error, bias, fit time and inference time per sample.

**Three selections (D-21):**

| Role | Configuration |
|---|---|
| Overall winner | lasso, Δ, F0, per-sector |
| Best MILP-embeddable | the same model (runner-up: lasso, Δ, F1) |
| Best deployable | lasso, Δ, F2, per-sector |

**All three are "not usable for irrigation decisions"**: their coefficient on planned water is 0 [phase2_linear_coefficients]. In S3, S4 and S5 the winner is persistence plus a constant drift: every lasso coefficient is 0 at α = 5.67.

### New figures
- `phase2_event_response_explore.png/.pdf`: event-aligned moisture response, training period (basis of D-16).
- `phase2_stageA_score_bar`, `phase2_score_bar` (.png/.pdf): selection score with seed error bars, coloured by MILP-embeddability. The MLP-level bar is clipped at −0.7 and labelled with its value.
- `phase2_stageA_heatmap`, `phase2_heatmap` (.png/.pdf): validation MAE (numbers) and skill vs persistence (diverging colour), configuration × sector.

### Deviations and new assumptions since Checkpoint 1
- D-14 … D-21 (above).
- F2 now includes the engineered past-only features, all node-measurable (D-20). The Phase-1 F2 had none.
- The hybrid follows R-21 literally: a is the immediate per-litre rise, fixed and not tuned (D-18).

### What looks suspicious (and what was checked)
1. **The winner is barely better than persistence (+3.7 % mean skill, positive in only 2 sectors) and has no water response.**
   - Checked: the coefficients show the lasso keeps only `soil_moisture`, a few weather terms and the intercept; there is no bug.
   - Persistence's validation MAE equals the Phase-1 L3 values (7.803 / 5.583 / 9.240 / 1.715 / 2.151), so the pipelines agree.
2. **Linear-level and linear-Δ give identical results.** This is expected: OLS with y(t) as an input absorbs the Δ shift. It is a check that the Δ wrapper is correct.
3. **MLP-level diverged in S1 (MAE 84.3).** The pipeline does not standardise the target (Q4).
4. **The hybrid is worse than persistence in S1 and S2** (11.2 and 16.8 vs 7.8 and 5.6). a·W uses the immediate per-episode rise over a whole day's volume, so it overshoots. This was predicted in D-18 before the run.
5. **Every water response is flat or small.** The two Adamo versions respond the most, and they are the least accurate tree models.

### Open questions for the reviewer
- **Q1. Phase 3 with water-flat models?** Under the rules, the three selections are all "not usable for irrigation decisions".
  - Options:
    - (a) take them to Phase 3 as selected, and report the flag;
    - (b) also carry to Phase 3 the best MILP-embeddable model with a non-flat response in most sectors (`xgb_mono | level | F0` = best Adamo, flagged only in S1 and S5), so the thesis has a decision-usable model, even though it is worse than persistence on MAE;
    - (c) first run Q2.
  - We recommend **(c), then (a) + (b)**.
- **Q2. Split the decision variable by timing.** `water_vol_to_24h` totals the planned water over 24 h, but the event curves show the effect fading within about 12 h.
  - Proposal: replace it by planned litres in (τ, τ + 12 h] and (τ + 12 h, τ + 24 h]. Both are still the planned decision (R-09), both still enter the MILP linearly, and the monotone constraint can apply to each.
  - Run as a labelled Stage C on the top configurations plus monotone trees, same budget.
  - This changes the input definition, so we need your approval.
- **Q3. Hybrid a.** Keep the literal R-21 design, which fails, or allow a = λ × event estimate with λ ∈ [0, 1] tuned in the inner CV (still a ≥ 0 and physically signed)?
- **Q4. MLP target scaling.** Re-run the MLP rows with a standardised target (TransformedTargetRegressor), labelled as a re-run, with both rows kept? It does not change the Stage-B finalists: MLP-Δ scored −0.187 and MLP-level −2.622.
- **Q5. Trees in Stage B.** The F0 screen sent no tree ensemble to Stage B, so trees never saw the moisture-history features (F1). Add the best MILP tree (XGBoost-Δ, −0.037) as a fifth Stage-B finalist, or keep R-17 as is?

### Plan for Phase 3 (after your answers)
1. Retrain the selected models (and any added by Q1 / Q2) on train + validation, and evaluate each **once** on the in-season test, logged to test_log.csv. Persistence, the Adamo reproduction and the R-18 best Adamo are evaluated alongside.
2. Apply the R-18 verdict rule:
   - beat both persistence and best Adamo on test MAE;
   - moving-block bootstrap CI of the per-sample error difference;
   - Wilcoxon test over sectors;
   - comparison with the paper (indicative);
   - number of sectors won.
3. Dry-down test once as a robustness check for the final models, persistence and Adamo (R-15). Pooled models are labelled "not leak-free" (R-12).
4. All Phase-3 figures, model cards, REPORT.md and DEFENSE_NOTES.md.

---


## Checkpoint 1: Adamo reproduced; ladder L0–L3; one test evaluation (2026-12-07)

Full write-up: **[reports/PHASE1_REPORT.md](PHASE1_REPORT.md)**. Every number below is copied from `reports/tables/phase1_*` (generated from `reports/results.csv` and `reports/test_log.csv`).

> **R-08: Adamo's f_s is a regressor** (p. 8, Sec. 4.3: "training f_s as a regressor rather than a classifier is a structural requirement of the EDML paradigm"). MAE and R² are computed on its continuous output. F1-macro and Accuracy are computed after mapping the prediction and the target to the five Table-2 classes. **Primary metric = MAE (% VWC) on Track M** (D-07).

### What was done
- Recorded R-01 … R-11 in DECISIONS.md and updated CLAUDE.md (option-C split, two tracks, rule 13).
- **Track M build** (`src/data/build_trackm.py`, `src/data/faults.py`, `src/features/trackm.py`):
  - true clock-time 24-h target, with nothing imputed;
  - one fault rule for all sectors (R-04, A-19);
  - pH/EC error codes set to missing;
  - S5 water at 0.4 L/min;
  - ERA5 weather lagged 1 h;
  - built from the merged layer, which gives the most valid pairs (32,713 vs 30,786).
- **Option-C split locked** (`src/data/split.py` → `data/splits/`). The 24-h gaps, the ≥ 3-event check and the pooled-exclusion flags are all saved. S3 needed 50/25/25.
- **Ladder L0–L3** for Adamo (per-sector XGBoost, defaults, monotone +1 on water) and persistence (`src/models/ladder.py`):
  - 5 fold seeds at L0–L2;
  - 975 rows appended to `reports/results.csv`.
- **The one allowed test evaluation of Adamo:** in-season test and dry-down test, 12 rows in `reports/test_log.csv`. A guard in code refuses a second run (D-12), and it did.
- Checked the R-06 EC question, built the input-availability table, and defined F2 / F2+EC.
- Water-response PDPs per sector (R-09) and an F1-definition diagnostic.
- 13 pytest tests:
  - the target builder;
  - the split: order, 24-h gaps, no training or validation target inside the next split, pooled exclusion, purging;
  - no future values in features, except the decision variable.
- New assumptions A-12 … A-22; decisions D-07 … D-13. Status of A-01 … A-11 updated.
- No new package was installed.

### Commands to reproduce
```powershell
.\.venv\Scripts\python.exe -m src.run_phase1 --config configs/phase1.yaml        # Track M, split, ladder, F1 diagnostic (~3 min)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage test    # ran once; now refuses (rule 2)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage tables  # rebuild tables from the logs
.\.venv\Scripts\python.exe -m pytest tests
```

### Key tables

**Reproduction of Table 3 at L0** [phase1_reproduction]. Values are ours (paper Table 3, p. 11), mean over 5 seeds:

| Sector | MAE | R² | F1-macro | Accuracy |
|---|---|---|---|---|
| 1 | 1.195 (1.71) | 0.958 (0.89) | 0.918 (0.97) | 0.925 (0.95) |
| 2 | 0.752 (0.60) | 0.970 (0.99) | 0.910 (0.97) | 0.944 (0.96) |
| 3 | 5.225 (3.69) | 0.575 (0.65) | 0.481 (0.66) | 0.701 (0.76) |
| 4 | 1.755 (2.07) | 0.909 (0.92) | 0.587 (0.92) | 0.847 (0.87) |
| 5 | 1.940 (2.08) | 0.983 (0.98) | 0.944 (0.98) | 0.939 (0.95) |

- **Gaps above 10 %:** MAE in S1 (−30 %, ours better), S2 (+25 %), S3 (+42 %) and S4 (−15 %, ours better); R² in S3 (−11.5 %); F1 in S3 (−27 %) and S4 (−36 %).
- **19 of the 20 paper values lie inside our per-fold range** (5 folds × 5 seeds) [phase1_L0_fold_spread]. The exception is S4 F1, explained by the dataset having 13 Saturation rows against 5 % in Fig. 5.
- Per-sector explanations are in PHASE1_REPORT §3. **No bug is suspected**, so per R-11 we continue.

**Ladder, MAE (% VWC)** [phase1_ladder]. Bold marks the better of Adamo and persistence:

| Sector | L0 Adamo | L0 persist. | L1 Adamo | L2 Adamo | L2 persist. | L3 val Adamo | L3 val persist. |
|---|---|---|---|---|---|---|---|
| 1 | 1.195 | 3.304 | 2.017 | 2.160 | **1.812** | **7.014** | 7.803 |
| 2 | 0.752 | 1.938 | 0.940 | 0.934 | **0.776** | 7.416 | **5.583** |
| 3 | 5.225 | 13.272 | 9.377 | 7.148 | **6.123** | 15.850 | **9.240** |
| 4 | 1.755 | 3.190 | 2.278 | 3.137 | **2.521** | 2.282 | **1.715** |
| 5 | 1.940 | 4.040 | 2.653 | 4.194 | **3.587** | 2.536 | **2.151** |
| all | 1.516 | 3.349 | 2.149 | 2.666 | **2.223** | 3.863 | **3.030** |

At L1, purging removes 18.8 / 15.3 / 77.0 / 16.5 / 17.8 % of the training rows.

**R² of L0 Adamo, all rows vs in-season rows only** [phase1_r2_season]:

| | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| All rows | 0.958 | 0.970 | 0.575 | 0.909 | 0.983 |
| In-season rows | 0.111 | 0.501 | 0.575 | 0.480 | 0.548 |

**One-time test of Adamo (trained on train + validation, seed 42)** [test_log.csv, phase1_adamo]:

| Sector | In-season test MAE (n) | Dry-down test MAE (n) | Dry-down bias |
|---|---|---|---|
| 1 | 7.761 (189) | 24.538 (5,406) | +24.538 |
| 2 | 8.414 (117) | 29.133 (7,954) | +29.133 |
| 3 | 12.925 (134) | 11.541 (1) | −11.541 |
| 4 | 3.005 (960) | 18.906 (2,623) | +18.906 |
| 5 | 2.372 (967) | 43.521 (1,316) | +43.521 |
| all | 3.955 (2,367), R² 0.750 | 27.240 (17,300) | +27.239 |

**Split and events** [phase1_events_per_split]. Rows, with events seen by rows (A-21) in brackets:

| Sector | Ratios | Train | Val | Test | Dry-down test |
|---|---|---|---|---|---|
| 1 | 70/15/15 | 845 | 157 (8) | 189 (6) | 5,406 |
| 2 | 70/15/15 | 527 | 108 (43) | 117 (79) | 7,954 |
| 3 | 50/25/25 | 267 | 129 (14) | 134 (4) | 1 |
| 4 | 70/15/15 | 4,339 | 821 (10) | 960 (6) | 2,623 |
| 5 | 70/15/15 | 4,389 | 849 (7) | 967 (7) | 1,316 |

**Pooled exclusion** [phase1_pooled_exclusion]. Training rows removed:
- strict (validation, test and dry-down windows ± 24 h): **7,983 of 10,367**;
- in-season windows only: **2,997**;
- S1 loses 810 of 845 either way.

**Fault rule** [phase1_fault_counts]. Flagged readings out of all readings:

| Sector | Flagged / readings | Main causes |
|---|---|---|
| S1 | 2,790 / 10,743 | mostly out-of-range codes |
| S2 | 129 / 10,475 | — |
| S3 | 8,687 / 10,100 | 8,538 exact zeros after the probe failed |
| S4 | 551 / 10,922 | — |
| S5 | 3,100 / 12,166 | 1,221 spikes from the 97 % sawtooth band, 958 below the 5 % floor in the September dry-down |

The 5 % floor is below the 0.1 % quantile of positive readings in S1, S2 and S4 (9, 7 and 41).

**EC** [phase1_ec_check]:
- 90.4–94.7 % of moisture readings have an EC reading from the same probe within 1 s.
- Pearson EC vs moisture: 0.934 / 0.950 / 0.084 / 0.554 / 0.937 for S1–S5.
- So the EC column is bulk EC from the moisture probe, almost a copy of moisture in S1, S2 and S5. This explains its top rank in Fig. 7.

**Water PDP** [phase1_water_pdp]:
- Adamo's curves are non-decreasing in all 10 panels (Track R and Track M).
- On Track M, a full day's maximum water moves predicted moisture by 1.15 to 6.62 points.
- The unconstrained diagnostic XGBoost falls somewhere along the curve in every panel: by up to 13.75 points (Track R S3), and by 0.387 to 1.940 points on Track M.

### New figures
- `reports/figures/phase1_ladder_mae.png/.pdf`: MAE from L0 to L3 per sector, Adamo vs persistence, with paper Table 3 markers.
- `reports/figures/phase1_fault_rule.png/.pdf`: every reading per sector, coloured by fault flag, with counts.
- `reports/figures/phase1_water_pdp.png/.pdf`: predicted moisture against planned water, monotone Adamo vs unconstrained XGBoost, Track R and Track M.

### Deviations from the paper and new assumptions since Checkpoint 0
- Track M departs from the paper on purpose (R-01, R-02, R-04, R-05, R-10): true 24-h point target, fault rule, error codes set to missing, S5 at 0.4 L/min, and weather lagged 1 h (A-14). The paper uses the value at t.
- Purged CV (L1, L2) is not in the paper (A-12).
- S3 uses 50/25/25 instead of 70/15/15 (R-03 allows this).
- New assumptions: A-12 … A-22 (CV settings, centred cleaning filters only select rows, weather lag, day_period edges, AquaGuard moisture mapping, target tolerance order, timing convention, fault-rule parameters, season end, event counting, test-model training set).
- New decisions: D-07 … D-13.
- The Phase-0 plan proposed a per-sector training-mean baseline as well. It was dropped in favour of persistence only (R-11, D-08).

### What looks suspicious (and what was checked)
1. **Persistence beats Adamo on Track M** at L2 in every sector and at L3 in 4 of 5. Checks:
   - persistence is the same code at L0, where Adamo beats it 2–3×;
   - L0 reproduces Table 3;
   - L1 persistence equals L0 persistence exactly (same target, no training).
   
   We read it as a real property of the true 24-h point target: soil moisture changes little in 24 h outside irrigation days. It is not a pipeline bug.
2. **Our L0 MAE beats the paper in S1 (−30 %) and S4 (−15 %).** A result that looks too good is supposed to be suspected. Checks:
   - L0 uses the paper's own (leaky) protocol, and purging alone (L1) raises S1 MAE to 2.017;
   - the paper value lies inside our fold range.
3. **Dry-down test failure.** Bias equals MAE: Adamo over-predicts on average by 18.9 to 43.5 points in S1, S2, S4 and S5, and bias = MAE means every row is over-predicted. Trees cannot predict below the targets they were trained on.
4. **The monotone constraint hides confounding rather than removing it.** Without it, more water predicts *lower* moisture in every sector, because irrigation was triggered by dry soil.
5. **L3 R² is unstable on small validation sets:** S2 −1.166 with 108 rows, S1 0.137 with 157 rows. The validation windows are short and low-variance. This is another reason to select on MAE.
6. **S3 test has 4 events and only 17 rows with planned water > 0.** S3 test results will be noisy.
7. **The fault-rule step order was changed once before any training** (D-11).

### Open questions for the reviewer
- **Q1. Pooled exclusion: strict or in-season?**
  - Strict (validation, test and dry-down windows ± 24 h) leaves 2,384 of 10,367 pooled training rows.
  - In-season (validation and test windows) leaves 7,370.
  - We propose **in-season** for training and selecting pooled models. The dry-down test of pooled models would be reported with a note that other sectors' contemporaneous rows were in training.
- **Q2. Phase-2 selection rule** (to be written in DECISIONS before training). We propose:
  - the **unweighted mean over the 5 sectors of the per-sector validation MAE**, so that S4 and S5 do not dominate;
  - ties within 1 std over seeds go to the MILP-embeddable, then the simpler model;
  - pooled-row MAE reported as secondary.
- **Q3. Inner CV for tuning.** TimeSeriesSplit inside each sector's training split, with **3 folds and a 24-h gap**. S3 has only 267 training rows, so 5 folds would leave fewer than 50 rows per inner fold. Acceptable?
- **Q4. Dry-down in training.** We plan to keep dry-down rows out of training and selection everywhere, as R-03 says. Confirm that no Phase-2 variant may train on them. That would be the only way to fix the dry-down failure, and it would remove the out-of-season test.
- **Q5. Sequence models** (Phase 2 item 11). We recommend **not** adding TensorFlow:
  - the in-season training sets are 267–4,389 rows per sector with many gaps;
  - F1 lag features give the same past-only history to every model.
- **Q6. Compute budget.** The candidates × {A, B} × {F0, F1, F2, F2+EC} × 50 trials × 5 seeds will exceed 30 minutes in total. We propose running each feature set as a separate command and will give a time estimate before the first long run. Is there a preferred order (F0 first)?

### Plan for Phase 2 (after "continue")
1. Write D-14 in DECISIONS.md: primary metric MAE, secondary metrics, and the selection rule (Q2).
2. `src/features/f1.py`: past-only engineered features, with tests. Candidates:
   - moisture lags at 10 min, 1 h, 3 h, 6 h and 24 h;
   - rolling means and slopes;
   - time since the last irrigation;
   - litres applied in the past 24 h;
   - hour and day of year (sin/cos).
3. `src/models/zoo.py` with the 14 candidates, plus monotone XGBoost, LightGBM and HistGB (R-09).
4. Preprocessing per R-05: native NaN for trees; past-only forward fill, then the training median, for the other models.
5. `src/models/tune.py`: Optuna, 50 trials or 10 min per model, inner TimeSeriesSplit on train only. Score on validation over 5 seeds.
6. Outputs: `reports/tables/phase2_comparison.{md,csv}`, the bar chart with error bars, the model × sector error heatmap, and the water PDP of every monotone candidate.
7. Select the overall winner, the best MILP-embeddable model and the best F2 model. No test-set access.

---


## Checkpoint 0: paper read, data audited (2026-12-07)

### What was done
- Saved the task prompt as `CLAUDE.md`, with an appendix naming the input files:
  - paper: `p2irre.pdf`;
  - dataset: `Soil Moisture, Irrigation Actuator and Weather Dat/`.
- Created `.venv` (Python 3.11.7) and a pinned `requirements.txt`. Stack: numpy, pandas, scikit-learn, scipy, matplotlib, seaborn, optuna, shap, joblib, pyyaml, xgboost, lightgbm, plus pytest and their dependencies.
- Read all 17 pages of the paper and wrote `reports/PAPER_SPEC.md`. It covers:
  - the task, inputs, algorithm, preprocessing and protocol;
  - every reported number with page/table;
  - prediction-level results kept separate from decision-level results;
  - an inventory of every figure and table, the baselines, and open questions.
- Wrote `src/data/audit.py`, driven by `configs/audit.yaml` and `configs/paths.yaml`. It profiles the raw, merged and preprocessed layers and tests how the published targets and water features were built. It also re-runs the authors' unmodified stage-02 code, compares the target's class mix with Fig. 5, computes descriptive correlations, and previews three possible splits.
- Wrote `reports/DATA_AUDIT.md` (including the paper-variable → column table and the AquaGuard availability table), `ASSUMPTIONS.md` (A-01 … A-11), `DECISIONS.md` (D-01 … D-06) and `README.md`.
- **No model was trained. No split was locked. No test data was touched.**

### Commands to reproduce
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.data.audit --config configs/audit.yaml   # about 1 min
```

### Key tables (from `reports/tables/00_audit_tables.md`)

**Prediction results to beat** (paper Table 3, p. 11, 3-day Stratified Group CV, XGBoost per sector):

| Sector | F1-Macro | Accuracy | MAE | R² |
|---|---|---|---|---|
| 1 | 0.97 | 0.95 | 1.71 | 0.89 |
| 2 | 0.97 | 0.96 | 0.60 | 0.99 |
| 3 | 0.66 | 0.76 | 3.69 | 0.65 |
| 4 | 0.92 | 0.87 | 2.07 | 0.92 |
| 5 | 0.98 | 0.95 | 2.08 | 0.98 |

**Published preprocessed data** [00_preprocessed_profile]:

| Sector | Rows | From | To | Gaps > 24 h | Irrigation onsets | Last validated event |
|---|---|---|---|---|---|---|
| 1 | 9,531 | 2025-02-28 | 2025-09-04 | 15 | 100 | 2025-07-13 |
| 2 | 11,929 | 2025-02-28 | 2025-09-23 | 15 | 242 | 2025-07-13 |
| 3 | 1,118 | 2025-02-14 | 2025-06-25 | 20 | 61 | 2025-07-11 |
| 4 | 12,676 | 2025-03-01 | 2025-09-23 | 12 | 310 | 2025-08-31 |
| 5 | 11,814 | 2025-02-11 | 2025-09-22 | 13 | 122 | 2025-08-30 |

**How the published columns were built** [00_construction_best, 00_realised_horizon_rows]:
- All windows are counted in **rows** of the cleaned series. The row-based reconstruction matches 100 % of rows outside each file's last 144.
- Water volumes use **1.1 L/min in every sector**; the paper's Eq. 14 says 0.4 for S5.

| Sector | "144 rows ahead" = exactly 24 h | Median span (h) | 90th pct span (h) | Max span (h) |
|---|---|---|---|---|
| 1 | 48.3 % | 24.67 | 155.6 | 524.2 |
| 2 | 60.1 % | 24 | 122.5 | 601 |
| 3 | 0 % | 335.7 | 551.8 | 678 |
| 4 | 30.1 % | 24.33 | 117.3 | 416.3 |
| 5 | 19.1 % | 28.33 | 115 | 639.8 |

**Authors' code re-run vs published files** [00_authors_rerun_vs_published]: 6,233 / 8,236 / 0 / 8,764 / 7,320 rows against 9,531 / 11,929 / 1,118 / 12,676 / 11,814 published. The code no longer produces the published files.

**Split preview** [00_split_preview]. Irrigated rows in validation / test per sector:

| Option | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| A: common cut dates (CLAUDE.md default) | 0 / no test rows | 0 / 0 | no val or test rows | 16 / 0 | 6 / 0 |
| B: per-sector row quantiles | 0 / 0 | 0 / 0 | 25 / 6 | 8 / 0 | 2 / 0 |
| C: per-sector, irrigation season only | 14 / 40 | 161 / 213 | 25 / 6 | 44 / 17 | 15 / 8 |

### New figures
- `reports/figures/00_series_per_sector.png`: raw vs retained soil moisture per sector (our version of Fig. 4).
- `reports/figures/00_missingness.png`: daily availability of the sensors and of the rows kept.
- `reports/figures/00_distributions.png`: target and `water_vol_to_24h` histograms with the K_s thresholds.
- `reports/figures/00_class_distribution_vs_paper.png`: class mix of the target vs Fig. 5.
- `reports/figures/00_daily_water.png`: daily applied water per sector.

### Deviations from the paper and new assumptions
- The dataset differs from the paper's description:
  - the targets are row-windowed, not 24 h;
  - the S5 flow rate is 1.1 L/min, not 0.4;
  - the date range is Feb–Sep, not Mar–Oct;
  - Sector 3 ends 2025-06-25, whereas Fig. 4 shows data to late July;
  - the class mix differs from Fig. 5 by up to 21.7 pp. See DATA_AUDIT §5.
- **Confirmed from the paper:** the model choice was restricted to MILP-embeddable tree ensembles (p. 10). Linear models and neural networks are named as embeddable (p. 6) but were not tried.
- Proposed assumptions for Phase 1: A-01, A-02, A-04 … A-11 (ASSUMPTIONS.md).

### What looks suspicious
1. **High R² may come from regime separation, not from learning the response to irrigation.**
   - In S1 and S2 the target is bimodal: an irrigated season around 40–55 % and a post-irrigation plateau around 15–22 % that fills August–September (`00_distributions.png`).
   - An R² of 0.99 (S2) is reachable by telling the two regimes apart.
   - Under random 3-day blocks, neighbouring days of the same plateau are in training.
2. **Leakage in the paper's protocol.**
   - Random 3-day blocks with a forward 144-row target mean that rows near a block edge have target windows reaching into neighbouring blocks, which may be in the training folds.
   - With row-counted windows, a "24-h" target can reach 678 h ahead.
3. **`water_vol_to_24h` is endogenous.** Irrigation was triggered by falling moisture. The Spearman correlation between `water_vol_to_24h` and the realised moisture change is −0.011 / −0.057 / −0.222 / 0.132 / 0.079 [00_pearson_with_target].
4. **EC is the top SHAP feature** (Fig. 7) and correlates 0.935 / 0.953 with the target in S1 / S2. This is plausible (EC tracks the probe's water content), but it is a likely season proxy. The AquaGuard node cannot measure EC.
5. **F1-Macro is above Accuracy** in S1, S2 and S5 (Table 3) despite heavy class imbalance. Their metric computation may differ from ours.
6. **S5 has 1,406 rows below 5 % VWC (415 exactly 0)**, from the February segment and the September dry-down. This looks like a probe out of the substrate, not real soil moisture.

### Open questions for the reviewer
- **Q1. Target.** Use the published row-windowed `target_mean_24h` (faithful to the published data, A-04)? Or rebuild a true clock-time 24-h mean from the merged layer (faithful to the paper's definition)? We propose the published target for the Phase-1 reproduction. The clock-time target could then be added as a labelled robustness row in Phase 2/3. Is that acceptable?
- **Q2. Split.** The CLAUDE.md default (option A) leaves S1 and S3 without test data and has no irrigation in any test set. We recommend **option C**: per-sector chronological 70/15/15 within each sector's irrigation season, with a 144-row purge gap at each cut, and the post-season dry-down reported as a separate out-of-season test. Alternatives are B (all rows, per-sector cuts) or A with S3 evaluated only under the paper's CV. Which one should we lock?
- **Q3. Sector-5 rows near 0 % VWC.** Keep them (faithful; affects 12 % of S5), or exclude them as sensor faults with a documented rule? Default: keep for the reproduction and flag them.
- **Q4. pH/EC error codes** (S3: 28 rows, S5: 33 rows). Keep as published for the reproduction (A-09), and filter in our F1/F2 pipelines? Or keep them everywhere?
- **Q5. AquaGuard F2 set.**
  - Does the forecast feed provide surface pressure and wind speed?
  - How many soil-temperature probes are there, and at what depths?
  - Which moisture depth (10 / 30 / 60 cm) should stand in for the paper's single probe?
  - Default: F2 = soil_moisture, weather_temp, weather_humidity, weather_rain, weather_radiation, soil_temperature_0-7cm, quarter, day_period, water_vol_past_4h, water_vol_to_24h.
- **Q6. Paper CV details** (A-06): 5 folds, stratified on the row's target class, 3-day blocks from each sector's first timestamp, seed 42. Acceptable?

### Plan for Phase 1 (after "continue")
1. `src/data/load.py` and `src/features/build.py` (F0 features, published target), with pytest tests for split ordering and no-future-value features.
2. `src/data/split.py`: lock the split chosen in Q2 and save cut dates and indices to `data/splits/`; add a test that train, validation and test do not overlap in time.
3. `src/models/adamo.py`: per-sector XGBoost with defaults and a +1 monotone constraint on `water_vol_to_24h`, run under (a) the paper's 3-day Stratified Group CV and (b) our chronological split.
4. Naive baseline. Persistence is the natural floor: ŷ = current `soil_moisture`, since the target is the mean moisture of the next 24 h. Also a per-sector training mean.
5. Shared metric code: MAE, RMSE, R², F1-Macro, Accuracy, MAPE, max error, bias. Rows go to `reports/results.csv`; the one allowed test evaluation of Adamo goes to `reports/test_log.csv`.
6. `reports/tables/phase1_reproduction.md`. If the main metric (R², the paper's selection metric) differs by more than 10 % in any sector, stop and list causes. Given the data-version differences above, a gap in Sector 3 is likely.
