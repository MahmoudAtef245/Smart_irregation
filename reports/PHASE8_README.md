# Phase 8: commands

Plan and decisions: `reports/PHASE8_PLAN.md`. Results: `reports/PHASE8_RESULTS.md`. Checkpoints: `reports/PHASE8_REVIEW_PACKET.md`.
Every command runs from the project root with the project's virtual environment (`.venv\Scripts\python.exe` on Windows).

## Step 8.1: baselines (laptop, about 10 min in total)
```
python -m src.models.phase8_baselines --run persist      # Persist-Last, Persist-24h; seeds 42-51; 500 records
python -m src.models.phase8_baselines --run ridge        # Ridge-Base, Ridge-Eng; seeds 42-46; 250 records
python -m src.models.phase8_baselines --run ridge_pg     # the same, purged outer and inner; sectors 1, 2, 4, 5; 200 records
python -m src.evaluation.phase8_baselines                # tables reports/tables/phase8_*
```
- Each run resumes: keys already in its record file are skipped.
- Each task stops the run if its test rows differ from the Phase 7 record for the same sector, seed and fold.

## Amendment a: extended Ridge grid (P8-D18; laptop)
```
python -m src.models.phase8_baselines --run ridge_ext      # Ridge-Base, Ridge-Eng; alpha 1e-3 ... 1e5; 250 records
python -m src.models.phase8_baselines --run ridge_ext_pg   # the same, purged; sectors 1, 2, 4, 5; 200 records
```

## Step 8.1b: two ET-Eng-M arms, EXPLORATORY (P8-D19, P8-D23; Kaggle, Phase 7 runner)
Configurations of `configs/phase7.yaml`:
- arm R24: `E-res`, `E-res-pg` (residual over the 24-h mean; model `src/models/phase8_residual.py`);
- arm RL: `E-RL`, `E-RL-pg` (y − soil_moisture(t); the existing Phase 4 `delta` target, no new code).
- Kaggle sessions: the notebook `notebooks/phase7_runner.ipynb` with the code zip of the commit before the run
  (`python -m src.models.phase7 --stage build-zip`). Parameter cell:
  - purged (both arms): `CONFIGS = ['E-res-pg', 'E-RL-pg']`, `SECTORS = [1, 2, 4, 5]`;
  - unpurged R24: `CONFIGS = ['E-res']`, `SECTORS = [1, 2, 3]` and `SECTORS = [4, 5]`;
  - unpurged RL: `CONFIGS = ['E-RL']`, `SECTORS = [1, 2, 3]` and `SECTORS = [4, 5]`.
- Merge into the record file `res` (`data/interim/phase8/res/L0/tasks.jsonl`):
```
python -m src.evaluation.phase7_merge --store res --zip data/external/phase8_kaggle/res-*/phase7_res_*.zip --expect res_all res_pg_all
```
  (`res_all` = E-res and E-RL, every sector, seed 42–46 and fold; `res_pg_all` = E-res-pg and E-RL-pg, sectors 1, 2, 4, 5.)
- Water check (seed 42) on Kaggle: `STAGE = "water"`, `CONFIGS = ['E-res', 'E-RL']`, `SEEDS = [42]`, `RECORD_DIRS` = a
  private records dataset holding the merged `L0/tasks.jsonl` and a marker file `RES81B_RECORDS`. Its
  `phase7_water_*` files are copied to `reports/tables/phase8_res_water_{identity,boxstats}.csv` and
  `phase8_res_water_deltas.csv.gz`.
- Tables (amendment a and 8.1b together):
```
python -m src.evaluation.phase8_81b
```

## Checks at the end of every step
```
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes
python -m pytest tests
```
