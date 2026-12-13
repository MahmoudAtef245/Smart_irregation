# Phase 7 review packet

**What this file is.** The Phase 7 checkpoints, kept here instead of in `reports/REVIEW_PACKET.md`, which stays unchanged under the add-only rule (P7-D04).

**Related files.** Plan: `reports/PHASE7_PLAN.md`. Decisions: `reports/PHASE7_DECISIONS.md`. Commands: `reports/PHASE7_README.md`.

---

## Step 7.1: environment, notebook, merge script, smoke test; reproduction gate prepared (2026-12-12)

### What I did
- **Recorded first** the member's answers to the plan: P7-D01 … P7-D09 in `PHASE7_DECISIONS.md`. This includes:
  - the three approved CLAUDE.md deviations (P7-D04);
  - the A-07 pooled vs fold-mean discrepancy (P7-D09; the fold mean stays primary).
- **Then recorded the implementation decisions** P7-D10 … P7-D15 and assumptions P7-A01 … P7-A02, before any run.
- **Plan addendum** (`PHASE7_PLAN.md` §10):
  - configuration F;
  - confirmation that every trial records the inner MAE and the inner F1-macro;
  - the full 5-seed Table 3 comparison of XGB-level-F1 (no constraint) from existing records.
  - The §1 S2 sentence is corrected to "equal at 2 d.p." (P7-D08); a second error in the same sentence ("the only seed-42 result") is corrected too.
- **`src/models/phase7.py`:**
  - `tune7`, `WeightedCandidate`, `MonoETCandidate`, `class_weights`, `select_f1_aware`;
  - the parallel runner `run_chunk`: parent-only writes, resume, a lock, repair of a line cut off mid-write;
  - the environment check (fails on any pinned version difference), the dataset check (32 SHA-256), and a cache build plus hash check;
  - the code-zip builder.
- **`src/evaluation/phase7_merge.py`:** merge plus validation, and the reproduction gate against `data/interim/phase4/L0`.
- **`src/evaluation/phase7_analysis.py`:** the Table 3 comparison from records.
- **`notebooks/phase7_runner.ipynb`** for Kaggle and Colab, and **`configs/phase7.yaml`**.
- **19 new tests:**
  - `tests/test_phase7_wrappers.py`
  - `tests/test_phase7_selection.py`
  - `tests/test_phase7_runner.py`
- **Local runs (small only):**
  - smoke: S3, seed 42, fold 0, 3 trials, all 10 tuned code paths plus the 3 f1sel paths;
  - timing probe: S4, fold 0, 3 trials;
  - a one-fold pre-gate check at the full budget;
  - a dry run of the notebook from the code zip, with only the pip step skipped.

### Git
- **Start commit:** `8935afb6c963ac4994a6980916e1ebb0a1fe5261`. **Branch:** `phase7-followup`.
- **Step 7.0 commit:** `088aa06` (plan).
- **Step 7.1 code commit:** **`2ec19e3d94cd76e669d4f908583173d208b2ed1c`**. The packet is committed after it; the packet commit changes no file under `src/`.
- **Code zip** (P7-D03, P7-D15):

| Item | Value |
|---|---|
| File | `data/external/phase7_kaggle/farmguard_phase7_code_2ec19e3d94.zip` (gitignored, not committed) |
| Size | 8.67 MB; 279 archived files + `PHASE7_COMMIT` + `PHASE7_FILES.sha256` |
| **SHA-256** | **`6b9ab1fd1afaa10b01abaf5ba726dae5574ed2b614e9c5ff49d5b43cb7b810c0`** (also in `…zip.sha256`) |
| Commit inside (`PHASE7_COMMIT`) | `2ec19e3d94cd76e669d4f908583173d208b2ed1c` |

- **Nothing pushed.**

### How resume handles an interrupted task (P7-D02 (b))
1. **Workers never touch the record file.** `run_task7` has no path argument; it returns its record. The parent appends it as one line (write, flush, fsync).
   - Test `test_parallel_workers_parent_writes`: 2 workers. Every record was computed in a worker process (its PID ≠ the parent's) and written by the parent.
2. **A task interrupted mid-run** (12-h limit, kill, crash) has produced no line. On restart, `run_chunk` reads the finished keys and runs every other task from the start. A task is deterministic (fixed outer seed, TPE sampler seed, model seeds, one thread per model), so the re-run produces the record the interrupted run would have produced. The pre-gate check and the D/D-rt pair in the smoke test show that a repeated task reproduces exactly.
3. **A line cut off mid-write** (kill during the append) is moved to `tasks.corrupt.jsonl` before anything new is appended. Without this, the next record would be glued onto the broken line.
4. **Test `test_resume_after_interrupt_and_cut_line`:**
   - a simulated session end while fold 2 runs leaves folds 0–1 recorded, a "STOPPED" log line and no lock;
   - a cut-off line is then added;
   - the resume moves the cut line aside, logs "2 already done, 2 to run", and ends with exactly 4 valid lines (folds 0–3, none repeated).
5. **Live check:** re-running the smoke chunk logged "10 already done, 0 to run".

### Per-trial records (request b): checked
- Every tuned task's record holds `trials`: per trial, the parameters, the inner MAE (objective), `user_attrs.inner_mae_folds`, `inner_f1_folds`, `inner_f1`, `inner_acc_folds` and `inner_acc`.
- In all 10 smoke records, every trial has `inner_f1`. The merge refuses a record without it.
- **Tests:**
  - `test_recording_changes_nothing`: identical trial parameters, objective values, chosen trial and refit predictions with and without the recording; monotone XGB-F0 with 12 trials (past TPE's 10 random start-up trials), and weighted monotone ET-F1;
  - `test_tune7_equals_phase4_tune`: the same best parameters and bit-identical predictions as `phase4.tune`, for ET-F1 and monotone XGB-F0.

### Local checks (small runs; no score below is a result)
- **Feature caches.** Rebuilt from the code, they are byte-identical to the Phase 4 caches in all 5 sectors (`reports/tables/phase7_cache_manifest.csv`, column `equals_phase4_cache`). Kaggle checks the LF-normalised hash (P7-A01).
- **Dataset.** 32/32 files equal to `phase4_dataset_manifest.csv`.
- **Smoke test** (`data/interim/phase7/smoke`, 3 trials):
  - every configuration ran end to end: A, B, C, D, E, F, D-rt, B-w, D-w, E-w, and B-f1sel, D-f1sel, E-f1sel.
  - D and D-rt gave identical records, as they must.
  - The MAEs from 3 trials are pipeline checks, not results, and are not reported.
- **Local pre-gate check** (`data/interim/phase7/pregate_local`): ET-level-F1 and XGB-level-F1, S3, seed 42, outer fold 0, **30 trials**, through the Phase 7 path. Compared by the gate code with `data/interim/phase4/L0`: **identical**. Same hyperparameters, max \|Δ prediction\| = 0, \|Δ\| = 0 in every metric, for both.
- **Notebook dry run** from the zip (pip skipped; a local folder stood in for `/kaggle/input`):
  - zip SHA-256 printed and matched;
  - 279/279 code files verified;
  - commit printed;
  - versions checked; 32/32 dataset files checked; caches checked;
  - a 5-task run with 2 workers; output zip written.
  - The merge read that zip and refused a second merge of it ("duplicate task").
- **Timing probe** (`data/interim/phase7/timing`; S4, fold 0, 3 trials, same 3 random-start trials for D, E and D-w):

| Configuration | Task time | Change vs D |
|---|---|---|
| D | 64.3 s | — |
| E | 64.8 s | +0.8 % |
| D-w | 66.6 s | +3.6 % |
| B | 25.9 s | — |

  So E ≈ 13.0–13.4 laptop CPU-h, not the plan's 13–19 h. Chunk plan: `PHASE7_README.md`.

### Key table (from existing records; no training): configuration F vs Table 3
From `reports/tables/phase7_F_table3_summary.csv`; full table in `PHASE7_PLAN.md` §10.3 and `reports/tables/phase7_F_table3.md`.
- **Beats Table 3:** XGB-level-F1 (no constraint, existing Phase 4 run) beats the published value in **14 of 20** cells: F1-macro 1/5, accuracy 4/5, MAE 5/5, R² 4/5.
- **Equal at 2 d.p.:** 0 of the wins. Of the losses, S2 accuracy (0.957 vs 0.96) and S5 F1-macro (0.976 vs 0.98) are equal at 2 d.p.
- **Seed range:** the published value is inside F's seed range in 6 of 20 cells.
- **Same losses as ET-level-F1:** F1-macro in S1, S2, S4 and S5; accuracy and R² in S2.
- **Check of the table code:** the same function on ET-level-F1 gives exactly the P-09 counts (14/20, 1 equal at 2 d.p., 18/20 better than the reproduction): `phase7_D_table3_summary.csv`.

### What looks suspicious or needs care
- **Smoke records carry the step 7.0 commit.** The smoke, timing and pre-gate records say `"commit": "088aa06"`. They ran from the working tree before the step 7.1 commit. No file under `src/` changed between those runs and commit `2ec19e3`, but the records cannot prove it. They are checks only and are never merged into the result records.
- **Python version on Kaggle and Colab.** Their Python minor version may differ from 3.11.7. This is not pinned (P7-A02); the gate decides whether it matters.
- **Unchecked Kaggle behaviour.** Whether Kaggle unpacks the uploaded zip has not been checked. The notebook handles both cases (P7-D15). If Kaggle unpacks it, the zip SHA-256 can only be compared with the value above, not recomputed there.
- **Privacy of the Kaggle datasets** cannot be checked from the notebook. It prints a reminder. Please set both datasets to **Private**.

### Your step: run the reproduction gate on Kaggle
1. **Upload** `farmguard_phase7_code_2ec19e3d94.zip` and the dataset folder as two **private** Kaggle datasets. Import `notebooks/phase7_runner.ipynb` (the copy in the zip is identical) and attach both datasets. Settings: CPU only, Internet On.
2. **Fill in the parameter cell:**
   - `EXPECTED_COMMIT = "2ec19e3d94cd76e669d4f908583173d208b2ed1c"`
   - `EXPECTED_ZIP_SHA256 = "6b9ab1fd1afaa10b01abaf5ba726dae5574ed2b614e9c5ff49d5b43cb7b810c0"`
3. **Run `CHUNK = "gate_S3"`** with Run All. About 5–10 min: 10 tasks, S3, D and F.
4. **Run `CHUNK = "gate_S2"`.** Set it, then re-run the parameter cell and the run and zip cells in the same session. About 15–30 min.
   - The output folder is shared, so the last zip holds both chunks.
   - Two separate "Save & Run All" versions also work; then bring both zips.
5. **Bring back the last output zip.** I then run:
   `.\.venv\Scripts\python.exe -m src.evaluation.phase7_merge --zip <zip> --expect gate_S3 gate_S2 --gate`
   This writes `reports/tables/phase7_gate.csv` with a verdict per configuration: identical → reuse D (and F); not identical → re-run in the new environment (P7-D05).

**Please also send** the printed lines "Python …", "os.cpu_count() = …" and "wall time this session". They let me turn the chunk plan's Kaggle speed range into a measured value.

### Deviations and new assumptions since step 7.0
- P7-D10 … P7-D15 and P7-A01 … P7-A02 (all in `PHASE7_DECISIONS.md`).
- The plan's E runtime assumption (13–19 CPU-h) is replaced by the measured ≈ 13.0–13.4.

### Open questions for the reviewer
1. **P7-D13 commit tolerance.** Later chunks may come from a newer commit if no file under `src/` changed, checked with `git diff` at merge time. Is this acceptable, or should every Phase 7 record come from one commit (and one zip)?
2. **P7-D12.** Should the f1sel of the monotone configuration that is *not* the better of B and E be run at all (it would be labelled "exploratory"), or skipped?

### Next (after the gate result)
- Merge, gate verdict, and update the chunk plan with the measured Kaggle speed.
- Then step 7.2: chunks A + C, B, E part 1, E part 2 (and D, F if the gate fails).
- The water-response and ablation analysis code is added to `phase7_analysis.py` at step 7.2, before any step 7.2 result is read.

---

## Step 7.1 addendum: first Kaggle gate attempt stopped at the feature-cache check (2026-12-12)

### What happened
- The first `gate_S3` session on Kaggle stopped before any task ran, with `FEATURE CACHE MISMATCH in sectors [1, 2, 3, 4, 5]`. This is the P7-D14 safety check.
- **Kaggle environment:** Python 3.13.18, 4 CPUs, Intel Xeon @ 2.20 GHz with AVX-512. All 39 pinned packages matched and all 32 dataset files matched.
- **Diagnosis:** a cell run on Kaggle compared each column of the rebuilt caches with the Phase 4 caches (column hashes).
  - 17 of the 21 engineered columns are identical.
  - Only `hour_sin`, `hour_cos`, `doy_sin` and `doy_cos` differ. These are the only columns computed with `np.sin`/`np.cos`.
  - numpy picks a different code path for these on a CPU with AVX-512, so the values differ by floating-point rounding. Neither the data nor the code differs.
- **The output zip came back empty** because the notebook printed only to the screen.

### Fix (P7-D16 in `PHASE7_DECISIONS.md`)
- **Reference caches in the zip.** The code zip now carries the five Phase 4 caches in `phase7_ref_caches/`. `build-zip` checks them against `phase7_cache_manifest.csv` when it builds the zip. Before the unchanged hash check, `prepare` copies them to where `phase4.track_r_data` reads its cache. Every F1 run on Kaggle therefore uses exactly the Phase 4 inputs, so the gate now tests only whether the models reproduce.
- **Notebook log.** The notebook now writes everything it prints to `notebook_log.txt` in the output folder. A failed run's zip therefore shows why it stopped.
- **Clean-tree check.** `build-zip` now ignores untracked files in its clean-tree check, because they are never archived. The member's dataset zip at the project root is untracked and was left alone.
- **Tests and dry run.** New test `test_ref_caches_replace_rebuilt_ones`. A local dry run of the notebook from the new zip produced a log containing "feature caches: the Phase 4 reference files from the code zip", 5/5 cache hashes OK, the task done, and `notebook_log.txt` in the output zip. The dry run first found a bug in the new log helper (`flush=` passed twice), which was fixed before the zip was built.

### New code zip (replaces the step 7.1 zip; upload this one only)

| Item | Value |
|---|---|
| Commit | **`8e2fbce41090205ac9b605824b1cc873f0c4b8da`** |
| File | `data/external/phase7_kaggle/farmguard_phase7_code_8e2fbce410.zip` (10.40 MB, 285 files) |
| **SHA-256** | **`ff5dc40a0ab69928bcfdd9cf8e5b73d20ef47df55d15d8231444c28bb990af8a`** |

- **Remove the old zip from Kaggle.** The old zip (`2ec19e3d94`) must not stay attached: the notebook stops if it finds two code zips.
- **Gate commit.** Gate records must come from this commit (P7-D13).

---

## Step 7.1 result: the reproduction gate on Kaggle (2026-12-12)

### How it ran
- **Who ran it.** Claude ran it through the Kaggle CLI, which is installed in its own environment outside the project. The member placed the API token on the machine themselves.
- **Notebooks.** Two private notebooks, `farmguard-phase7-gate-s3` and `farmguard-phase7-gate-s2`. Each is `notebooks/phase7_runner.ipynb` with only the parameter cell filled in.
- **Inputs.** The private datasets `code-data` (commit `8e2fbce`, unpacked by Kaggle; all 285 files verified) and `soil-moisture-irrigation-actuator-and-weather` (32/32 files OK).
- **Environment.** Python 3.13.18, 4 CPUs; all 39 pins equal; feature caches = the Phase 4 files (P7-D16), 5/5 hashes OK.
- **Wall time.** `gate_S3`: 10 tasks in 5.3 min. `gate_S2`: 5 tasks in 11.2 min.
- **Saved outputs.**
  - Output zips (gitignored) in `data/external/phase7_kaggle/`: `phase7_gate_S3_20261212_125636.zip` (SHA-256 `5d1401876f4a614530ffbaa4f8cd9e54dc2db95ffde9de37f09df25c33df51f4`) and `phase7_gate_S2_20261212_130106.zip` (SHA-256 `1fc40f45c943e05dbce80e37699667d27a939fc38d6e379e1f6afbf15b18dff3`).
  - Notebook logs: `data/interim/phase7/kaggle_logs/`.
  - Merged records: `data/interim/phase7/L0/tasks.jsonl`.

### Gate table (`reports/tables/phase7_gate.csv`; differences = \|Kaggle − Phase 4\| on the outer test fold)

| Config | Sector | Fold | Identical | Max \|Δ pred\| | \|Δ MAE\| | \|Δ R²\| | \|Δ F1-macro\| | \|Δ accuracy\| |
|---|---|---|---|---|---|---|---|---|
| D | 2 | 0 | no | 0.0543 | 0.0001 | 0.0000 | 0.0011 | 0.0004 |
| D | 2 | 1 | no | 0.0228 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| D | 2 | 2 | yes | 0 | 0 | 0 | 0 | 0 |
| D | 2 | 3 | yes | 0 | 0 | 0 | 0 | 0 |
| D | 2 | 4 | no | 0.8769 | 0.0216 | 0.0004 | 0.0000 | 0.0000 |
| D | 3 | 0–4 | yes (5/5) | 0 | 0 | 0 | 0 | 0 |
| F | 3 | 0 | no | 4.2960 | 0.1997 | 0.0333 | 0.0645 | 0.0415 |
| F | 3 | 1 | no | 3.3138 | 0.1970 | 0.0414 | 0.0152 | 0.0050 |
| F | 3 | 2 | no | 7.4784 | 0.0443 | 0.0017 | 0.0213 | 0.0000 |
| F | 3 | 3 | no | 8.7250 | 0.2623 | 0.0027 | 0.0560 | 0.0444 |
| F | 3 | 4 | no | 4.7434 | 0.0090 | 0.0010 | 0.0088 | 0.0044 |

**Verdict.** GATE D: NOT IDENTICAL (8/10 folds identical). GATE F: NOT IDENTICAL (0/5).

### Why (P7-D17)
- **Extra Trees.** The model fits reproduce. Optuna's TPE suggestions differ in the last digit from trial 10 onward, the end of the random start-up phase. On S3 this changed nothing; on S2 two folds moved to other trials. The test differences are at the rounding level: \|Δ MAE\| ≤ 0.022, \|Δ F1\| ≤ 0.0011.
- **XGBoost.** It does not reproduce across Windows and Linux. With identical parameters, already in trial 0, the inner MAE is 4.239 on the laptop and 5.648 on Kaggle. Its subsampling random draws are implemented differently by the two compilers' C++ standard libraries.

### Consequence (pre-registered rule P7-D05)
- **D and F are re-run on Kaggle** with 5 seeds × 5 folds. Configuration F is therefore **not** the "existing Phase 4 run". Every Phase 7 comparison (B − F, E − D, A … E vs D) stays within the Kaggle environment.
- **Phase 4 and P-09 numbers stay unchanged** for their own claims.
- **Kaggle self-check.** The D and F re-runs include the seed-42 gate tasks again. The merge (`--allow-identical-repeats`) then also checks that Kaggle reproduces itself.

### Measured Kaggle speed (same tasks, sum of task times, Kaggle ÷ laptop)
- **Per task:** D S3 1.67×, D S2 0.91×, F S3 1.71×. So a Kaggle task takes about 1.3× as long as on the laptop, with 4 tasks in parallel.
- **Planning rule:** Kaggle wall time ≈ laptop CPU-h × 1.3 ÷ 4.

### Step 7.2 chunk plan, updated (Kaggle wall-time estimates; 12-h limit per session)

| Chunk | Content | Laptop CPU-h | Kaggle wall (est.) |
|---|---|---|---|
| A + C | `CONFIGS=["A","C"]` | ≈ 8.3 | ≈ 2.7 h |
| B | `CONFIGS=["B"]` | ≈ 6.3 | ≈ 2.0 h |
| E-1 | `CONFIGS=["E"]`, `SECTORS=[1,2,3]` | ≈ 6.5 | ≈ 2.1 h |
| E-2 | `CONFIGS=["E"]`, `SECTORS=[4,5]` | ≈ 6.6 | ≈ 2.1 h |
| D-1 | `CONFIGS=["D"]`, `SECTORS=[1,2,3]` | ≈ 6.4 | ≈ 2.1 h |
| D-2 | `CONFIGS=["D"]`, `SECTORS=[4,5]` | ≈ 6.5 | ≈ 2.1 h |
| F | `CONFIGS=["F"]` | ≈ 6.0 | ≈ 2.0 h |
| **Total** | 7 sessions | ≈ 46.6 | ≈ 15 h if run one after another; less in parallel, up to Kaggle's limit on sessions running at once |

### Open question for the reviewer
- **Approve step 7.2 with the D and F re-runs above?** Claude would push the 7 notebooks, merge the outputs, and run the analysis code. The water-response and ablation analysis is added to `phase7_analysis.py` before any step 7.2 result is read.

---

## Step 7.2: ablation A–F and water response — CHECKPOINT 7.2 (2026-12-12)

### What was done
- 7 private Kaggle sessions (code `8e2fbce`, dataset `code-data`), 750 tasks: A, B, C, D, E, F × 5 sectors ×
  seeds 42–46 × 5 folds. All sessions ended COMPLETE.
- Merged with `phase7_merge --expect full:A,B,C,D,E,F --allow-identical-repeats` → 750 records, one environment
  (commit 8e2fbce, Python 3.13.18, 4 CPUs). The 15 gate tasks repeated in these sessions are identical to the gate
  run (same predictions, same hyperparameters).
- Ablation tables with the code fixed before results (`32f1d9f`, P7-D18): `python -m src.evaluation.phase7_analysis --stage ablation`.
- Water check on Kaggle (private session `farmguard-phase7-s72-water`, code dataset `farmguard-phase7-code-32f1d9f`,
  records dataset `farmguard-phase7-water72-records` = the 150 seed-42 records + the 25 Phase 4 R predictions):
  175/175 refits reproduce their records exactly, R included; **water check passed**.
- Figures (new script `src/viz/phase7_figures.py`, presentation only, reads the tables):
  `phase7_ablation_table3`, `phase7_ablation_effects`, `phase7_water_response` (PNG 300 dpi + PDF).
- Results write-up: `reports/PHASE7_RESULTS.md`.

### Output zips (`data/external/phase7_kaggle/s72/`, gitignored; SHA-256)
| zip | SHA-256 |
|---|---|
| phase7_s72_F_20261212_152420.zip | 6429114732f83d0100fa995b3fe3c986de97e7a543fb88f18badada72efc05e3 |
| phase7_s72_D1_20261212_161120.zip | d2661b51f598e3907681ae97a042119b17144246ae4c689814102c6a6f40f816 |
| phase7_s72_D2_20261212_161112.zip | 03c59c9aa4fb2d7eb06021f7b6f9fa2d57ca63d543cc8fe275b01bae290d4125 |
| phase7_s72_E1_20261212_161235.zip | 6e3d7585c90ace28c734144d4fc240483dc1403b3691623204c6db555a9d3b49 |
| phase7_s72_E2_20261212_161948.zip | e4664b10aeed22c0abac5cd264336df7a56e6dc96a6a82ec3b3a67e8c1986334 |
| phase7_s72_B_20261212_173355.zip | e658cca05b6a935992ef324df858615df75ce263296565a121f475acfd054a10 |
| phase7_s72_AC_20261212_192157.zip | c777ee26eab06fc7d11597d93ddec5f7ce42411e4d2cca84cd85dac6c5f382a4 |
| phase7_s72_water_20261212_193600.zip | 14ec6557ff7c5c5766b0dde453aa434168061ec3ea4dd0d9d2a76b1ef787c8cf |

### Commands to reproduce the tables and figures from the merged records
```
python -m src.evaluation.phase7_merge --zip data/external/phase7_kaggle/s72/phase7_s72_{F,D1,D2,E1,E2,B,AC}_*.zip --allow-identical-repeats --expect full:A,B,C,D,E,F
python -m src.evaluation.phase7_analysis --stage ablation
python -m src.viz.phase7_figures
```
(The water tables come from the Kaggle water session; XGBoost refits only reproduce on the platform that trained them, P7-D17.)

### Key tables
Cells (of 20) where the mean beats the published Table 3 value (`phase7_ablation_table3_counts.csv`):
A 6 · B 14 · C 6 · D 14 · **E 15** · F 13. F1-macro: D 1, E 1, others 0.

Mean effects over sectors (`phase7_ablation_decomposition.csv`, MAE in % VWC, negative = first better):
features B − A ΔMAE −0.628, ΔF1 +0.061; D − C ΔMAE −0.608, ΔF1 +0.047 (better in 5/5 seeds in every sector);
algorithm D − B ΔMAE −0.176, ΔF1 +0.009; constraint E − D ΔMAE +0.058, ΔF1 +0.004; B − F ΔMAE +0.000, ΔF1 +0.005.

Water: monotone R, A, B, E never lower the prediction when water is added; unconstrained C, D, F do so for
5.8 %–53.8 % of test rows depending on sector and amount (`phase7_water_boxstats.csv`).

### Deviations, new assumptions, things that look suspicious
- The figure script was added after the results were read; it only draws numbers from the tables (no analysis choice).
- F on Kaggle beats 13 cells vs 14 on the laptop (Phase 4 records): the platform effect of P7-D17, not a code change.
- Nothing looks too good: the improvements over the reproduction come from the F1 features, as in Phase 4.

### Open questions for the reviewer
- Approve step 7.3 (3a/3b/3c and the D-rt ET re-tune, code `8e2fbce`, on Kaggle)? A time estimate per chunk will be
  given before pushing.
- Should 7.3 focus on E (best cells, monotone) as well as D? The pre-registered plan names B, D, E for the
  class-weight and F1-aware variants, so no change is needed unless you want one.

### Next
Stop here. Step 7.3 only after approval. Nothing has been pushed to GitHub.

---

## Step 7.3: F1 audit, class weights, F1-aware choice — CHECKPOINT 7.3 (2026-12-13)

### What was done
- 3a audit and the reviewer requests after 7.2, no training (`phase7_3a*.csv`, `phase7_3a.md`, `phase7_review72.md`; P7-D20 to P7-D22).
- 6 private Kaggle sessions (code `8e2fbce`, dataset `code-data`): D-w, E-w, D-rt, 375 tasks, all COMPLETE (about 2.6–2.75 h each).
- 1 private session `farmguard-phase7-s73-f1sel` (0.20 h): E-f1sel and D-f1sel, 250 tasks, reading base trials from the private
  dataset `farmguard-phase7-f1sel73-records` (the 125 E and 125 D-rt records).
- Water check `farmguard-phase7-s73-water` (code `32f1d9f`, 0.07 h): 100/100 refits exact; **passed**.
- Merged: 1375 records. Record-level check `phase7_records_check --since 434c5e3 2a248fd`: every gate and 7.2 record present and unchanged, 0 duplicate keys.
- D-rt = step 7.2 D in 125/125 tasks (max |Δp| = 0), the P7-D19 criterion.
- Analysis: `phase7_analysis73 --stage 3bc` (code fixed before results). Write-up: `PHASE7_RESULTS.md`, step 7.3.
- On branch `phase7-followup`; nothing pushed.

### Output zips (`data/external/phase7_kaggle/s73/`, gitignored; SHA-256)
| zip | SHA-256 |
|---|---|
| phase7_s73_Dw1_20261212_223518.zip | 124277cb688eefa26feab236c75d80b0155806ddd99e97b06db03f96d906f121 |
| phase7_s73_Dw2_20261212_221535.zip | b1ada72d4acf8e0d96dc2e008d6dc6f2c125fa62666b0bd68ada5c7e6dda4969 |
| phase7_s73_Ew1_20261212_223049.zip | b62ff61bcc8d3bc8da11778ec6cd37d2f979a27405a0041a499030c6dbc8bf11 |
| phase7_s73_Ew2_20261212_222351.zip | 2300146e7a8c444c45cfe598567519e07c25b802b16f68d965632ae7a3c76a4d |
| phase7_s73_Drt1_20261212_223217.zip | d3e746bb34ce6866e803310c1f0548836f4627f8c55ccd11958caf4f83127fe2 |
| phase7_s73_Drt2_20261213_005301.zip | b676f77a68f527f6dac2ec3f2c6f9d2a1f598b5a0c0bcdaed0f9b3b4ed878d79 |
| phase7_s73_f1sel_20261213_011446.zip | 5b82dd5cd61c46fafbad7e191c3a727728ec52c99598f093ffd851b8e9cd9f78 |
| phase7_s73_water_20261213_012444.zip | a9511fc8127c6daff58a856378095bc8330ab93493788b8288d0f69b595455f4 |

Records bundles uploaded as private Kaggle datasets: `f1sel73_records.zip` 5e531e0bc163363277d4d6bc73775987bc68754679f5745a6df73979902963ad,
`water73_records.zip` 5d9a5e81781cb9549f7f33c0d4d74b06e2e055cc7e948267de259b36fd9eccc1.

### Commands to reproduce the tables from the merged records
```
python -m src.evaluation.phase7_merge --zip data/external/phase7_kaggle/s73/phase7_s73_{Dw1,Dw2,Ew1,Ew2,Drt1,Drt2}_*.zip --expect full:D-w,E-w,D-rt
python -m src.evaluation.phase7_merge --zip data/external/phase7_kaggle/s73/phase7_s73_f1sel_*.zip --expect full:D-w,E-w,D-rt,D-f1sel,E-f1sel
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd
python -m src.evaluation.phase7_analysis73 --stage 3a
python -m src.evaluation.phase7_analysis73 --stage 3bc
python -m src.evaluation.phase7_review72
```
The `phase7_73_water_*` tables are the Kaggle water session's `phase7_water_*` files, renamed so the step 7.2 tables are not overwritten.

### Key tables
Win / tie / loss against Table 3 at 2 d.p. (20 cells; unrounded "better" in brackets; `phase7_73_win_tie_loss.csv`, `phase7_ablation_win_tie_loss.csv`). A = the paper's architecture tuned with our search space, not the authors' unpublished hyperparameters:
A 4/3/13 (6) · D = D-rt 13/1/6 (14) · **E 13/3/4 (15)** · D-w 13/3/4 (15) · E-w 12/3/5 (13) · D-f1sel 13/1/6 (14) · E-f1sel 13/3/4 (14).
F1-macro beats the paper only in sector 3, in every configuration.

Seed-paired changes, mean over sectors (`phase7_73_changes.csv`; MAE in % VWC, positive = worse):
D-w − D ΔF1 +0.003, ΔMAE +0.117 · E-w − E ΔF1 −0.005, ΔMAE +0.155 · D-f1sel − D-rt ΔF1 −0.001, ΔMAE +0.003 · E-f1sel − E ΔF1 −0.001, ΔMAE +0.025.

S2 Stress F1 (`phase7_73_weights_per_class.csv`): D 0.741 → D-w 0.828; E 0.818 → E-w 0.810. S3 Stress and S4 Saturation: 0 in all.
F1-aware choice equals the MAE choice in 4–8 of 25 tasks per sector (`phase7_73_f1sel_choice.csv`).

### Deviations, new assumptions, things that look suspicious
- The first merge of the f1sel zip stopped at the final rename (`WinError 5`, a Windows file lock); the record file was untouched (still 1125 records). The temporary file was removed and the same command re-run.
- The `phase7_73_` water tables are renamed copies of the session output (a fixed-name output of the 32f1d9f code); no content changed.
- Nothing looks too good: the variants change little, and the largest effect (weights in S3) is a loss.

### Open questions for the reviewer
- Step 7.4 (ensemble) and 7.5 (confirmation on seeds 47–51): approve, change or stop? The pre-registered plan carries E forward; 3b/3c give no variant that beats it on cells.
- D-w gains in S2 F1 but loses in S3 MAE and fails the water check. Report only, or consider a monotone variant with sector-specific weights (new, exploratory, would need its own pre-registration)?

### Next
Stop here. Step 7.4 only after approval. Nothing has been pushed to GitHub.

---

## Step 7.4: ensemble and candidate decision — CHECKPOINT 7.4 (2026-12-13)

### What was done
- The member's decisions of 2026-12-13 were recorded before any 7.4 result (commit `029d23c`):
  - P7-D23: 7.4 members B and E by the D-48 rule, and the candidate rule;
  - P7-D24: 7.5 scope (candidate + A on seeds 47–51), purge scope, D-w report-only;
  - `PHASE7_PLAN.md` §11: the purged CV (143 rows before and 143 rows after each test block), pre-registered;
  - the 7.3 conclusions on 3c ("not a tuning problem") and D-w.
- The ensemble code and tests were committed before results (`047825f`; `src/evaluation/phase7_ensemble74.py`, `tests/test_phase7_ensemble74.py`). Nothing was trained and nothing ran on Kaggle.
- Item 7 of your message was already done: P7-D22 (Fig. 5 S4 is Excess 5.0 %, Saturation 4.9 %) and the rare-class table for A–F (`phase7_3a_rare_class_training.csv`, `phase7_review72.md`), both in commit `77a12c8`.

### Result
- **ENS = 0.5 B + 0.5 E:** 14 wins, 3 ties, 3 losses at 2 d.p. (15 better unrounded), against E's 13 / 3 / 4 (15).
- Mean sector MAE is 1.3596 vs E 1.4077. ENS is lower in 4 of 5 sectors, in 4–5 of 5 seeds each; sector 3 is worse (+0.047, 2/5).
- ΔF1 vs E is −0.001 on average.
- **Water check passed:** Δ_ENS = 0.5 Δ_B + 0.5 Δ_E from the exact step 7.2 refits, and the share of negative Δ is 0 % everywhere.
- **Candidate rule (P7-D23):** all three conditions hold, so **the candidate for step 7.5 is ENS.**
- **Caveat:** the members were chosen on the same folds that are reported here (as D-41), so these numbers are slightly optimistic.

### Commands
```
python -m src.evaluation.phase7_ensemble74
```

### Step 7.5 and purged CV: plan and time estimate (not started)
The estimates come from the recorded Kaggle task times of seeds 42–46 (sum of task times ÷ 4 workers). Kaggle sessions do not run on the laptop.

| run | tasks | CPU-h | wall on Kaggle |
|---|---|---|---|
| 7.5: A, seeds 47–51 | 125 | 3.4 | ≈ 0.9 h |
| 7.5: B, seeds 47–51 | 125 | 8.3 | ≈ 2.1 h |
| 7.5: E, seeds 47–51 (2 sessions, sectors 1–3 / 4–5) | 125 | 21.2 | ≈ 2.7 h each |
| purged CV: A-pg, B-pg, E-pg, seeds 42–46 | 375 | ≈ 33 (training sets slightly smaller) | ≈ 3 h in 4 parallel sessions |

- **7.5:** about 3 h with 3–4 parallel sessions.
- **Code that runs 7.5:** the training code needs no change. Seeds 47–51 are passed through the notebook's `SEEDS` parameter (code `8e2fbce`).
- **Code for 7.5 tables:** a new analysis script for seeds 47–51 (ENS formed as in 7.4; win / tie / loss vs the paper; head-to-head ENS − A, k/5; water check of the seed-47 refits of B and E) will be committed before results.
- **Code for the purge:** `strict_purge` and a task option go in `src/models/phase7.py` (a Phase 7 file), with tests. A new code zip goes into a new private dataset, committed before the run.

### Git size report (item 8; report only, nothing changed)
- **Phase 7 files in `HEAD`:** 1467 files, 122.9 MiB in total.
  - `data/interim/phase7/L0/tasks.jsonl`: 82.9 MiB
  - `reports/tables/phase7_*`: 20.0 MiB
  - `data/interim/phase7/L0/pred/*.npz` (1375 files): 18.4 MiB
  - figures: 0.9 MiB
  - the rest: under 0.5 MiB
- **Files over 50 MB in `HEAD`: one, `data/interim/phase7/L0/tasks.jsonl` (82.9 MiB ≈ 86.9 MB).**
  - GitHub warns above 50 MB and refuses files above 100 MB.
  - Step 7.5 (375 tasks) and the purge (375 tasks) add roughly 25 MB each at the current ~62 KB per record. The file would then pass 100 MB, and a push would be refused.
  - Each committed version of the file is also kept in history. The local pack is 128.3 MiB.
  - Listed under the push items below.
- `git fsck` is clean. `git count-objects` warns about 5 orphaned `.idx` files in `.git/objects/pack` (leftovers of an automatic repack); they are harmless and were left as they are.

### Deviations, new assumptions, things that look suspicious
- The ENS water check reuses the step 7.2 member refits instead of refitting again. This is exact because the ensemble is linear; it is recorded in P7-D23 before the result.
- The purge pre-registration leaves the inner tuning folds unpurged, and purges only the target-window overlap (not the lag features); see plan §11. The alternative would be to purge the inner folds as well.

### Open questions for the reviewer
- Approve step 7.5 on Kaggle (A, B, E on seeds 47–51; ≈ 3 h), then the purged CV (A-pg, B-pg, E-pg; ≈ 3 h)?
- Before any push, `tasks.jsonl` needs a decision. Possible options: keep it local only, store it compressed (`.jsonl.gz`), split it per step, or use Git LFS (a new tool, so it needs your approval).

### Next
Stop here. Step 7.5 only after approval. Nothing has been pushed to GitHub.

---

## Step 7.5 and purged CV — CHECKPOINT 7.5 (2026-12-13)

### What was done
- **Before any run (commit `a0b0b5e`):**
  - P7-D25: storage. Each step has its own record file; the 82.9 MiB main file is frozen and unchanged; no Git LFS; nothing over 95 MB is committed.
  - P7-D26 and `PHASE7_PLAN.md` §12: the purge applies inside the inner folds too; S3 is not estimable; the reading rule.
  - P7-D27: 7.5 execution and the seed-47 water check.
  - Code with tests: `strict_purge`, the `--store` merge, `phase7_store`, `records_check --all-files --sizes`, `phase7_confirm75`.
- **7.5:** 3 private Kaggle sessions (code `8e2fbce`, unchanged): A, B, E on seeds 47–51, 375 tasks, all COMPLETE, in about 2.7 h. Merged with `--store s75`.
- **Purged CV:**
  - The first two sessions (code `a0b0b5e`) stopped after about 2 minutes, at the notebook's file check, before any task ran. Kaggle had decompressed the two `.csv.gz` tables inside the code zip.
  - Fix: P7-D28, commit `fb4ebef`. The zip now leaves out `*.gz`; no other change.
  - Re-run: 3 sessions (A-pg + B-pg, E-pg × 2), sectors 1, 2, 4, 5, seeds 42–46, 300 tasks, all COMPLETE. Merged with `--store purge`; the 300 expected tasks were checked one by one (0 missing, 0 extra, 0 duplicate).
- **Water check:** `farmguard-phase7-s75-water` (code `fb4ebef`) refitted B and E on seed 47 from a private records dataset (the 50 seed-47 B and E records). 50/50 refits are exact; **passed**.
- **Analyses:** `phase7_confirm75 --stage s75` and `--stage purge`. Write-up: `PHASE7_RESULTS.md`, step 7.5 and purged CV.
- On branch `phase7-followup`; nothing pushed.

### Output zips (`data/external/phase7_kaggle/s75/`, `.../purge/`, gitignored; SHA-256, each equal to the one printed in its Kaggle log)
| zip | code | SHA-256 |
|---|---|---|
| phase7_s75_AB_20261213_044958.zip | 8e2fbce | a4a60a791cd287d87258a239075af9520a3adec2d0ebed27cee68ca502a0006b |
| phase7_s75_E1_20261213_045408.zip | 8e2fbce | 266d02ee362d014219fa9bed6fa18ee4b0470fa40710df0fdc0a49b6b548b0f3 |
| phase7_s75_E2_20261213_044943.zip | 8e2fbce | ac472532804796eb899890042a6b5d6fc6d9746e772f4c03d1a52eb75c317464 |
| phase7_s75_water_20261213_050357.zip | fb4ebef | c9220f6de586e2040c3febc7117f81c8c00e9d98d09887695f9860ccffd3bf6d |
| phase7_pg_AB_20261213_033312.zip | fb4ebef | 83ccadc1915e9ed4b84f365864de2b6b5f54d82e31c43c06a140654b1265b8ce |
| phase7_pg_E1_20261213_025305.zip | fb4ebef | 97022ef4a345d89993080d83ad8a81a57a252c295c613470498451b137787b5a |
| phase7_pg_E2_20261213_034824.zip | fb4ebef | 9edc180041b06b4b2bea9f7295bcff72e226c4b95c20ee90883d9327b462bef6 |

- Code zip `farmguard_phase7_code_fb4ebeffb6.zip`: b66c8c0e516013ba3371abed6ea96464f04c9d5535bb0afa822ec006cd0f28a4, private dataset `farmguard-phase7-code-fb4ebef`.
- Records bundle `water75_records.zip`: f4569f0c8632f0bc0d0e30682ab58fc3432c286f35597520f7919843a47fdbc4, private dataset `farmguard-phase7-water75-records`.

### Commands
See `PHASE7_README.md`, "Step 7.5 and purged CV".

### Key results
**Step 7.5, win / tie / loss against Table 3 at 2 d.p.** (unrounded "better" in brackets; A = the paper's architecture tuned with our search space, not the authors' unpublished hyperparameters):

| config | seeds 42–46 | seeds 47–51 |
|---|---|---|
| A | 4/3/13 (6) | 4/2/14 (4) |
| B | 13/3/4 (14) | 14/2/4 (14) |
| E | 13/3/4 (15) | 13/3/4 (14) |
| **ENS** | **14/3/3 (15)** | **14/2/4 (15)** |

- **Cell outcomes the same on both seed sets:** ENS 19/20, E 18/20, B 17/20, A 19/20. Every change is a borderline cell (tie ↔ win or tie ↔ loss). ENS's one change is S5 F1, tie → loss (0.976 → 0.975; paper 0.98).
- **Mean sector MAE on seeds 47–51:** ENS 1.3596, E 1.3829, B 1.5177, A 2.1180. ENS is lower than E in 4 of 5 sectors; S3 is again the exception.
- **Head-to-head against A:** ENS and E are better than A in 20/20 cells on the mean on both seed sets. Per cell on seeds 47–51, ENS is better in 20–25 and E in 19–25 of the 25 seed–fold pairs.
- **Water check (seed 47):** refits exact; 0 % negative Δ for E and ENS in every cell; **passed**.
- On seeds 47–51 the P7-D23 rule would again choose ENS over E. No new final model is declared.

**Purged CV** (sectors 1, 2, 4, 5; robustness only, never compared with the paper):

| comparison | mean MAE x | mean MAE A | cells x better | x beats A (pre-registered) |
|---|---|---|---|---|
| ENS − A, purged | 1.709 | 2.353 | 16/16 | yes |
| E − A, purged | 1.698 | 2.353 | 15/16 | yes |
| ENS − A, unpurged | 0.915 | 1.397 | 16/16 | yes |
| E − A, unpurged | 0.987 | 1.397 | 16/16 | yes |

- **What the purge costs, mean MAE:** A +68 %, E +72 %, ENS +87 %, B +103 %.
- **What the purge costs, F1-macro:** −0.06 (A) to −0.10 (B, E, ENS); the largest drop is S4, −0.21 to −0.24 for B, E and ENS.
- Every metric gets worse in every sector, in 5/5 seeds in all but three cells (4/5).
- Under the purge ENS no longer beats E (1.709 vs 1.698).

### Checks
- `phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes`: record-level append-only; the main file is identical to its blob at 32e0c9d; main 1375 + s75 375 + purge 300 = 2050 records, 0 duplicate keys; all files ≤ 95 MB. The largest is still the frozen main file, 86.9 MB; the new record files are 24.1 and 22.3 MiB.
- **Git diff check:**
  - `8935afb..HEAD`: M only for `.gitignore` and `README.md` (both from `b27bad8`).
  - `b27bad8..HEAD`: M only for Phase 7 files.
- **Tests:** `pytest tests`: 69 passed (the existing tests unchanged).
- **File sizes before the commit:** 5624 files checked (HEAD tree + 696 staged), none over 95 MB.

### Deviations, new assumptions, things that look suspicious
- P7-D28: the code zip leaves out `*.gz`, after the first purge sessions stopped at the file check. No task ran on the failed attempt. The 7.5 sessions were not affected.
- The purge merge has no `--expect` (`full:` would demand S3); the 300 tasks were checked against the expected list instead.
- The `phase7_75_water_*` tables are renamed copies of the water session's `phase7_water_*` files; no content changed.
- ENS's mean sector MAE is 1.3596 on both seed sets. This was checked: 1.35956 vs 1.35962, and the per-sector values differ (S1 0.718 vs 0.754, S5 1.225 vs 1.175). It is a coincidence at four decimals.
- Nothing looks too good. The fresh seeds give the same picture, slightly noisier, and the purge lowers every metric, as expected.

### Open questions for the reviewer
- ENS loses its edge over E under the purge (and in S3 on both seed sets). Is the 4-sector, unpurged advantage enough for you to keep ENS as the Phase 7 candidate in the write-up, or should E and ENS be presented side by side?
- Phase 7 has now run every pre-registered step. Close Phase 7 with a summary section (no new runs), or is there a further step you want?

### Next
Stop here. Nothing has been pushed to GitHub.

---

## Phase 7 closed — step 8.0 (2026-12-13; no runs)

### What was done
- **P7-D29 (POST HOC, member's decision after checkpoint 7.5):** E is the recommended model for deployment and the main model of the paper material, with ENS reported next to it in every table. ENS stays the candidate selected by the pre-registered rule P7-D23, and that record is unchanged. The final choice stays with the member and the supervisor.
- **Closing table**, from recorded predictions only: `src/evaluation/phase7_close.py` → `phase7_close_e_ens.csv` / `.md`. It shows E and ENS side by side on seeds 42–46, seeds 47–51 and the purged CV.
- **Closing summary** in `PHASE7_RESULTS.md` ("Phase 7 closing summary"): the outcome of every step, the side-by-side table, the post-hoc recommendation, and the open items before any push.
- **Phase 8 pre-registered** in `reports/PHASE8_PLAN.md` before anything is computed: steps 8.1 and 8.2, every decision rule, and the list of new files.

### E and ENS (mean MAE over sectors, % VWC; `phase7_close_e_ens.csv`)
| evaluation | sectors | E | ENS |
|---|---|---|---|
| seeds 42–46, unpurged | 1–5 | 1.408 | 1.360 |
| seeds 47–51, unpurged | 1–5 | 1.383 | 1.360 |
| seeds 42–46, purged | 1, 2, 4, 5 | 1.698 | 1.709 |

### Open items before any push
See `PHASE7_RESULTS.md`, closing summary, and the list below. Nothing has been pushed.

---

## Items to fix only when the member approves a push ("push approved")
- `reports/academic_docs/01_Original_Paper_vs_Our_Best_Findings.docx` (pre-Phase 7, commit `8935afb`), Table 13 (evidence map), row "Selection-effect check; qualitative clock-time-target limitation": it cites `reports/REPORT.md §11`. The clock-time target with the chronological split is reported in `REPORT.md` **§6** (P8-D15, 2026-12-13). Not edited now.
- `README.md` (changed by `b27bad8`, already on the `smart` remote) says `data/interim/` is "not in git", but the Phase 7 records under `data/interim/phase7/` are force-added. Fix the sentence then; not now (P7-D21, add-only rule).
- Fig. 5, Sector 4 (P7-D22): `configs/audit.yaml` (`paper_fig5_class_pct`, S4) and `reports/tables/00_class_distribution_vs_paper.csv` (row "4, paper Fig. 5") swap Excess and Saturation. Correct values: Excess 5.0 %, Saturation 4.9 %. The comparison document `01_Original_Paper_vs_Our_Best_Findings` (Table 9) is correct and needs no change. These are pre-Phase 7 files, so they are left as they are until you approve the fix.
- `data/interim/phase7/L0/tasks.jsonl` is 82.9 MiB (over GitHub's 50 MB warning) and will pass the 100 MB hard limit after step 7.5 and the purge. Decide how to store it before any push (item 8, 2026-12-13); nothing changed now.
  - Decided 2026-12-13 (P7-D25): the file stays frozen as it is (86.9 MB, under the 100 MB limit, over the 50 MB warning). Steps 7.5 and the purge are in their own record files (24.1 and 22.3 MiB). Every commit is checked for files over 95 MB.
