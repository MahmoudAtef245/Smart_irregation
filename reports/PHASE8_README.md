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

## Step 8.1c: confirmation of arm R24 on seeds 47–51 under the purge (P8-D24) and the irrigation-response check (P8-D25)
- Kaggle sessions, **unchanged code** (the code dataset of commit `b47d790`), runner parameter cell only, `SEEDS = [47, 48, 49, 50, 51]`:
  `CONFIGS = ['E-res-pg']` and `CONFIGS = ['E-pg']`, each with `SECTORS = [1, 2]` and `SECTORS = [4, 5]` (4 sessions, 200 tasks).
- Merge into the record file `res` (no `--expect`: no chunk exists for these tasks; the analysis checks completeness):
```
python -m src.evaluation.phase7_merge --store res --zip data/external/phase8_kaggle/conf-*/phase7_conf_*.zip
```
- Water check (b), laptop (seed-47 purged refits of E-res-pg and E-pg), then the tables and the rule outcome:
```
python -m src.evaluation.phase8_confirm --stage water
python -m src.evaluation.phase8_confirm --stage tables
```
- If a laptop refit does not reproduce its record (P8-D24; it happened for 4 of 20 E-pg refits), repeat the water check
  on Kaggle: the code zip of the commit holding `phase8_confirm.py`, a private records dataset with the merged
  `L0/tasks.jsonl` and a marker file `CONF81C_RECORDS`, and `notebooks/phase7_runner.ipynb` with its run cell (5)
  replaced by: `prepare`; copy the records to `data/interim/phase8/res/L0/`; create the empty folder
  `data/interim/phase7` (the record paths go through `phase7/..`); link the dataset folder into the code folder;
  `python -m src.evaluation.phase8_confirm --stage water`; copy `reports/tables/phase8_conf_water_*` to the output.
  The laptop tables are kept as `phase8_conf_water_laptop_*`.
- Observed irrigation response (plausibility check; uses the confirmation water deltas if present, so run it after
  the water check):
```
python -m src.evaluation.phase8_irrigation
```

## Step 8.2: paper material (P8-D27 ... P8-D30)
Outputs: `reports/paper/phase8/` (tables `*.csv` + `*.md`, `PAPER_NUMBERS.md`, `paper_numbers.csv`) and
`reports/paper/phase8/figures/` (`*.png` at 300 dpi, `*.pdf`, `captions.md`).
- Kaggle water re-check of step 8.1c, saved for repetition (P8-D27): `notebooks/phase8_conf_water_kernel.ipynb` and
  `notebooks/phase8_conf_water_kernel-metadata.json`. Upload the private datasets named in the metadata (code zip of
  commit `84947fb`; the merged `res` record file with a marker file `CONF81C_RECORDS`), then
  `kaggle kernels push -p <folder holding the two files, the metadata renamed to kernel-metadata.json>`.
- Refits (P8-D29), laptop first:
```
python -m src.evaluation.phase8_refit --stage ridge-water
python -m src.evaluation.phase8_refit --stage shap --tag laptop
```
- A configuration whose laptop SHAP refits do not all reproduce their records (ET-Eng-M, `E-pg`: 18 of 20) is
  refitted on Kaggle: `notebooks/phase8_shap_kernel.ipynb` with `notebooks/phase8_shap_kernel-metadata.json`
  (code zip of commit `8865463`; records dataset with `purge/L0/tasks.jsonl` and a marker file `SHAP82_RECORDS`).
  It runs `python -m src.evaluation.phase8_refit --stage shap --configs E-pg --tag kaggle`; copy its
  `phase8_82_shap_identity_kaggle.csv` and `phase8_82_shap_kaggle.csv` to `reports/tables/`.
- Tables, figures and numbers:
```
python -m src.evaluation.phase8_paper --shap-tag E-res-pg=laptop,E-pg=kaggle
python -m src.viz.phase8_figures
python -m src.evaluation.phase8_paper_numbers
```

- After checkpoint 8.2 (P8-D31): irrigation timing check (descriptive; writes `phase8_82_irrigation_timing.csv`
  and the labelled post-hoc `phase8_82_irrigation_timing_in_season_posthoc.csv`):
```
python -m src.evaluation.phase8_irrigation_timing
```

## Checks at the end of every step
```
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes
python -m pytest tests
```
