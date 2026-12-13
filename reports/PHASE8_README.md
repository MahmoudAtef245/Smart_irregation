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

## Checks at the end of every step
```
python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd 32e0c9d --all-files --sizes
python -m pytest tests
```
