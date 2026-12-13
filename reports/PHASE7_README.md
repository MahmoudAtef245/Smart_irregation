# Phase 7: how to run each step

**Approved deviation.** This file replaces new rows in the main `README.md`, which stays unchanged under the add-only rule (P7-D04).

**Background documents.** Plan: `reports/PHASE7_PLAN.md`. Decisions: `reports/PHASE7_DECISIONS.md`. Checkpoints: `reports/PHASE7_REVIEW_PACKET.md`.

**Where things run.** All long runs happen on Kaggle (or Colab) through `notebooks/phase7_runner.ipynb`. This laptop runs only smoke tests, merges and analysis.

## Local commands (PowerShell, from the project root)

| What | Command | Time |
|---|---|---|
| Phase 7 tests | `.\.venv\Scripts\python.exe -m pytest tests -q` (all 52 tests; the Phase 7 ones take about 2 min) | ~2 min |
| Package versions = requirements.txt | `.\.venv\Scripts\python.exe -m src.models.phase7 --stage env` | s |
| Dataset SHA-256 (32 files) | `.\.venv\Scripts\python.exe -m src.models.phase7 --stage verify-data` | ~5 s |
| Feature caches vs `phase7_cache_manifest.csv` | `.\.venv\Scripts\python.exe -m src.models.phase7 --stage prepare` | s |
| Smoke test (S3, seed 42, fold 0, 3 trials, every code path) | `.\.venv\Scripts\python.exe -m src.models.phase7 --stage run --chunk smoke --out data/interim/phase7/smoke --workers 4`, then the same with `--chunk smoke_f1sel` | ~1 min |
| Code zip for Kaggle (clean tree, from a commit) | `.\.venv\Scripts\python.exe -m src.models.phase7 --stage build-zip --commit HEAD` → `data/external/phase7_kaggle/` (gitignored) | s |
| Merge outputs brought back + gate | `.\.venv\Scripts\python.exe -m src.evaluation.phase7_merge --zip <zip> [<zip> ...] --expect gate_S3 gate_S2 --gate` | ~1 min |
| Table 3 comparison of an existing Phase 4 run | `.\.venv\Scripts\python.exe -m src.evaluation.phase7_analysis --stage table3-existing --which F` | s |

**Console encoding.** If a table print fails on the Windows console (`UnicodeEncodeError`), run `$env:PYTHONIOENCODING = "utf-8"` once in the session.

## Running a chunk on Kaggle

**1. Upload two datasets.** Each must be **Private** (Kaggle → Datasets → New dataset → Visibility: Private):
- (a) the code zip `data/external/phase7_kaggle/farmguard_phase7_code_<commit>.zip`;
- (b) the folder `Soil Moisture, Irrigation Actuator and Weather Dat` with all files unchanged (CC BY 4.0; attribution in `data/README.md`).

  If Kaggle unpacks the zip, that is fine: the notebook then checks every file against `PHASE7_FILES.sha256` instead of hashing the zip.

**2. Create the notebook.** New notebook → File → Import notebook → `notebooks/phase7_runner.ipynb`. Then:
- Add Input: both datasets;
- Settings: Accelerator **None**, Internet **On** (needed for `pip install`).

**3. Set the parameters.** Edit **only** the parameter cell: `CHUNK`, or `CONFIGS` / `SECTORS` / `SEEDS` / `FOLDS` for a custom chunk. Optionally fill `EXPECTED_COMMIT` and `EXPECTED_ZIP_SHA256` with the values from the review packet.

**4. Run.** Use *Save Version → Save & Run All* for long chunks: they keep running after you close the browser, up to 12 h. Each finished task is in `/kaggle/working/phase7/L0/tasks.jsonl` at once. The last cell writes `/kaggle/working/phase7_<chunk>_<time>.zip`.

**5. Bring the result back.** Download the output zip and run the merge locally (table above).

**Resuming a chunk cut off by the 12-h limit:**
- Add the earlier version's output as an input dataset, set `RESUME_FROM` to that zip or folder, and run the same chunk.
- Finished tasks are skipped. Tasks that were running when the session ended left no record, so they run again from the start and give the same result.
- Merge only the **last** zip of a resumed chunk, which contains the earlier records too. Merging both zips is refused as duplicates; `--allow-identical-repeats` accepts only identical repeats.

**Colab.** Put the code zip and the dataset folder in `DRIVE_DIR`. The output goes to `DRIVE_DIR/phase7_out`, so a cut session resumes from Drive by itself. Colab usually has 2 vCPUs, so it runs at about half Kaggle's speed.

## Chunk plan

**Basis.**
- CPU-hours per configuration on this laptop: Phase 4 measured times (`data/interim/phase4/L0/tasks.jsonl`, `time_s`), scaled by the screen-time ratios of PHASE7_PLAN §8.
- Monotone ET (E) and the weights: the step 7.1 timing probe below.
- Kaggle wall time ≈ CPU-h ÷ (2.5 … 4) at equal per-thread speed. The gate gives the real ratio; the plan is updated then.

| Step | Chunk (session) | Content | Laptop CPU-h | Kaggle wall (estimate) |
|---|---|---|---|---|
| 7.1 | `gate_S3` | D (ET-level-F1) + F (XGB-level-F1), S3, seed 42, 5 folds | 0.20 | ~5–10 min |
| 7.1 | `gate_S2` | D, S2, seed 42, 5 folds | 0.76 | ~15–30 min |
| 7.2 | A + C | `CONFIGS=["A","C"]`, all sectors, seeds 42–46 | ≈ 8.3 | ≈ 2.1–3.3 h |
| 7.2 | B | `CONFIGS=["B"]` | ≈ 6.3 | ≈ 1.6–2.5 h |
| 7.2 | E part 1 | `CONFIGS=["E"]`, `SECTORS=[1,2,3]` | ≈ 6.5 | ≈ 1.6–2.6 h |
| 7.2 | E part 2 | `CONFIGS=["E"]`, `SECTORS=[4,5]` | ≈ 6.6 | ≈ 1.7–2.6 h |
| 7.2 | (only if the gate fails) D, F | as E, in 2 + 1 chunks | 12.95 + 6.0 | ≈ 4.7–7.6 h |
| 7.3c | D-rt (lowest priority, P7-D06) | 2 chunks as E | 12.95 | ≈ 3.2–5.2 h |
| 7.3b | D-w; then B-w or E-w | 2 chunks each for ET | ≈ 13.4 + (6.5 or 13.4) | ≈ 5–11 h |
| 7.3c | `B-f1sel` or `E-f1sel`; `D-f1sel` | refits only; `RECORD_DIRS` = the base output | < 0.5 | minutes |

Per-sector CPU-h of ET-level-F1 in Phase 4: S1 2.50, S2 3.39, S3 0.53, S4 3.49, S5 3.04. For XGB-level-F1: S1 0.87, S2 1.47, S3 0.59, S4 1.80, S5 1.27.

Several Kaggle sessions can run at the same time (one per chunk). Each has its own output zip, and the merge accepts several zips.

### Timing probe at step 7.1 (`data/interim/phase7/timing`)
S4, seed 42, outer fold 0, 3 trials, 4 workers on this laptop. Timing only; no score is used. Because TPE's first trials are random draws from the same seed, D, E and D-w drew the same three parameter sets, so their times compare like for like.

| Configuration | Trial times (s) | Task (s) |
|---|---|---|
| D (ET-F1) | 14.4, 4.8, 30.9 | 64.3 |
| E (monotone ET-F1) | 14.5, 4.9, 31.1 | 64.8 (+0.8 %) |
| D-w (weighted ET-F1) | 14.5, 5.1, 32.4 | 66.6 (+3.6 %) |
| B (monotone XGB-F1) | 11.1, 9.2, 1.4 | 25.9 |

**Result:** the monotone constraint adds no measurable cost to Extra Trees, and the weights add about 3 %. E is therefore estimated at ≈ 13.0–13.4 CPU-h. This replaces the plan's 13–19 h assumption.

## Step 7.2 tables and figures (after merging the Kaggle zips)
```
python -m src.evaluation.phase7_analysis --stage ablation
python -m src.viz.phase7_figures
```
The water check runs on Kaggle with the notebook parameter `STAGE = "water"` (see `PHASE7_REVIEW_PACKET.md`, step 7.2).

## Step 7.3 tables (after merging the Kaggle zips)
```
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd
python -m src.evaluation.phase7_analysis73 --stage 3a
python -m src.evaluation.phase7_analysis73 --stage 3bc
python -m src.evaluation.phase7_review72
```
3c (E-f1sel, D-f1sel) runs on Kaggle with `RECORD_DIRS` pointing to a records dataset that holds the base records (E, D-rt) as `L0/tasks.jsonl`; the water check as in step 7.2 with `CONFIGS = ['D-w', 'E-w', 'D-f1sel', 'E-f1sel']`. Full commands: `PHASE7_REVIEW_PACKET.md`, step 7.3.

## Step 7.4 tables (recorded predictions only, nothing trained)
```
python -m src.evaluation.phase7_ensemble74
```

## Step 7.5 and purged CV (each step in its own record file, P7-D25)
```
python -m src.evaluation.phase7_merge --zip data/external/phase7_kaggle/s75/s75-*/phase7_s75_*.zip --store s75 --expect full:A,B,E --expect-seeds 47 48 49 50 51
python -m src.evaluation.phase7_merge --zip data/external/phase7_kaggle/purge/pg-*/phase7_pg_*.zip --store purge
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes
python -m src.evaluation.phase7_confirm75 --stage s75
python -m src.evaluation.phase7_confirm75 --stage purge
```
The 7.5 water check runs on Kaggle with `STAGE = "water"`, `CONFIGS = ['B', 'E']`, `SEEDS = [47]` and `RECORD_DIRS` = a records dataset holding the seed-47 B and E records as `L0/tasks.jsonl`. Its `phase7_water_*` files are copied to `reports/tables/phase7_75_water_{identity,boxstats}.csv` and `phase7_75_water_deltas.csv.gz` before `--stage s75`.
The purge merge has no `--expect` because `full:` covers all five sectors and S3 is not run (P7-D26); the 300 tasks (3 configurations × sectors 1, 2, 4, 5 × seeds 42–46 × 5 folds) were checked one by one.

## Phase 7 closing table (step 8.0; recorded predictions only)
```
python -m src.evaluation.phase7_close
```
