# FarmGuard-IS: beating the Adamo et al. (2026) soil-moisture model

Graduation project, AquaGuard Egypt (Smart Irrigation). Rules and plan: [CLAUDE.md](CLAUDE.md).

## Start here

- Final results (thesis chapter): [reports/REPORT.md](reports/REPORT.md)
- Reviewer entry point: [reports/REVIEW_PACKET.md](reports/REVIEW_PACKET.md)
- Plain-English defence notes: [reports/DEFENSE_NOTES.md](reports/DEFENSE_NOTES.md)
- Every decision and assumption: [reports/DECISIONS.md](reports/DECISIONS.md), [reports/ASSUMPTIONS.md](reports/ASSUMPTIONS.md)

## Repository map

| Folder | What is in it |
|---|---|
| `configs/` | One YAML config per phase / script (all paths, seeds and hyperparameters) |
| `src/data/` | Data audit, Track M builder, split, dataset version checks |
| `src/features/` | Feature engineering (past values only) |
| `src/models/` | Adamo reproduction ladder, candidate models, Phase 4 nested CV |
| `src/evaluation/` | Metrics, bootstrap / Wilcoxon tests, water check, report builders |
| `src/viz/` | Figure code |
| `src/run_phase*.py` | One entry point per phase (see the table below) |
| `tests/` | pytest tests: target builder, split (no overlap, 24-h gaps), no future data in features |
| `data/splits/` | The locked train / validation / test cut dates |
| `data/processed/` | Derived data and saved test predictions (CC BY 4.0, see [data/README.md](data/README.md)) |
| `models/<name>-v1.0/` | Saved final models with preprocessor, feature list, config and `model_card.md` |
| `reports/` | Reports, `results.csv`, `test_log.csv`, `tables/`, `figures/`, `paper/`, `supervisor/`, `academic_docs/` |
| `notebooks/` | Exploration only; no reported number comes from a notebook |

Not in git: the paper PDF, the original dataset (folder and zip), `data/external/`, `.venv/` and most of `data/interim/`, which `.gitignore` excludes except for the run records committed on purpose (`data/interim/phase4/`, `data/interim/phase7/` and `data/interim/phase8/`: task records, prediction files and logs).

## Setup (Windows, Python 3.11)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Inputs, which are read-only and not in git, must sit in the project root:
- `p2irre.pdf`: the paper.
- `Soil Moisture, Irrigation Actuator and Weather Dat/`: the paper's Mendeley dataset.

## One command per phase

| Phase | Command | Output |
|---|---|---|
| 0: paper + data audit | `.\.venv\Scripts\python.exe -m src.data.audit --config configs/audit.yaml` | `reports/tables/00_*`, `reports/figures/00_*`, `data/interim/authors_rerun/` |
| 1: reproduce Adamo (ladder L0–L3) | `.\.venv\Scripts\python.exe -m src.run_phase1 --config configs/phase1.yaml` (about 3 min) | `data/processed/trackM_*`, `data/splits/`, `reports/results.csv`, `reports/tables/phase1_*`, `reports/figures/phase1_*` |
| 1: one-time test of Adamo | `.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage test` | `reports/test_log.csv`. **Already run on 2026-12-07; refuses a second run (rule 2)** |
| 2 + 2.5: compare algorithms, Stage C | `.\.venv\Scripts\python.exe -m src.run_phase2 --config configs/phase2.yaml` (Stage A about 10 min, Stage B about 5 min, Stage C about 7 min, water check about 5 min; cached, so a re-run resumes) | `reports/tables/phase2_*` (Checkpoint 2.5: `phase2_stageC`, `phase2_water_check`, `phase2_comparison_ABC`, `phase2_phase3_list`), `reports/figures/phase2_*`, `data/processed/trackM_eng_*`, `data/processed/trackM_wtime_*`, rows `p2A-*` / `p2B-*` / `p2C-*` in `reports/results.csv` |
| 3: final test evaluation | `.\.venv\Scripts\python.exe -m src.run_phase3 --config configs/phase3.yaml` (test run about 1 min, analysis about 2 min; the test run happens **once**: the guard refuses a second one, and re-running only regenerates tables, figures and cards from the saved files) | `data/processed/phase3_*`, `models/*-v1.0/`, `reports/tables/phase3_*`, `reports/figures/phase3_*`, rows `phase3` in `reports/test_log.csv`, `reports/REPORT.md` |
| 4 prep: dataset version check (R-48) | `.\.venv\Scripts\python.exe -m src.data.compare_versions --config configs/dataset_versions.yaml --step manifest` then `--step download` (about 480 MB into `data/external/`, gitignored) then `--step rows` | `reports/tables/phase4_dataset_*` |
| 4: Track R nested CV (R-42 … R-49) | `.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage <pilot / screen / rescreen / rank / finals_chain / tables>`. Long stages: see "Running a long Phase 4 stage" below. Measured on this laptop: screen about 2.6 h; `finals_chain` (R-51) 14.8 h (step 1 L1 1.2 h, step 2 L0 12.9 h, step 3 L1 0.7 h). `tables` and the 4b audit take under a minute and re-run no model | `data/interim/phase4/<level>/` (tasks.jsonl, pred/, progress.log), `reports/tables/phase4_*`, `reports/figures/phase4_*`, rows `P4-*` in `reports/results.csv` |
| 5: paper evidence (P-00) | `.\.venv\Scripts\python.exe -m src.evaluation.paper_evidence --config configs/phase4.yaml` (about 10 s; reads the Phase 4 records, trains nothing) | `reports/tables/p5_*`; prose in `reports/PAPER_EVIDENCE.md` (paper-safe vs supervisor-only) and `reports/SUPERVISOR_COMPARISON.md` (internal) |
| 6: supervisor documents (P-09) | `.\.venv\Scripts\python.exe -m src.evaluation.p09_reports --config configs/p09_reports.yaml --stage all` (tables and docs a few seconds; labelled refits about 23 min; trains or tunes nothing new; `--stage tables`, `figures` or `docs` re-run only those parts) | `reports/supervisor/COMPARISON.md` (A), `reports/paper/METHODS_AND_RESULTS.md` (B), `reports/paper/FIGURE_MAP.md`, `reports/{paper,supervisor}/figures/*`, `reports/tables/p9_*`, `data/processed/p9_shap_*` |
| 5: purge check (B-02) | `.\.venv\Scripts\python.exe -m src.evaluation.purge_check --config configs/phase4.yaml` (about 1 min; trains nothing) | `reports/tables/p5_purge_check*` |

Tests: `.\.venv\Scripts\python.exe -m pytest tests`. They cover the 24-h target builder, the split (order, 24-h gaps, pooled exclusion, purging) and no future data in the features.

Phase-1 steps one by one (what `src.run_phase1` runs):
```powershell
.\.venv\Scripts\python.exe -m src.data.build_trackm --config configs/phase1.yaml    # Track M + fault rule
.\.venv\Scripts\python.exe -m src.data.split --config configs/phase1.yaml           # option-C split (deterministic)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage ladder
.\.venv\Scripts\python.exe -m src.evaluation.f1_variants --config configs/phase1.yaml
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage tables  # rebuild tables from the logs only
```


## Running a long Phase 4 stage (R-49)

Each long stage (`screen`, `final`, `robust`) is a standalone process that can be stopped and resumed. One task is one (configuration, sector, seed, outer fold). Each finished task is written to `data/interim/phase4/<level>/tasks.jsonl` the moment it completes (`<level>` = `screen`, `L0` or `L1`).

**Start.** Open a PowerShell window in the project folder and leave it open:
```powershell
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage screen
```
Use the later stages only after the reviewer approves them. The window prints one line per finished task.

**Finals (R-51): one chained job.** `--stage finals_chain` runs three steps in one process:
1. L1: ET-level-F1 + the reproduction.
2. L0 finals: the 5 finalists + references.
3. L1: the rest of the L0-final top 2.

Progress of all three: `--stage status --of finals_chain`. Chain log: `data\interim\phase4\finals_chain.log`. Resume = the same command; finished tasks and steps are skipped. The steps can also be run one at a time: `--stage robust_first`, `--stage final`, `--stage robust_top2`.

**Check progress** from any other window, while the stage is running or after it stops:
```powershell
.\.venv\Scripts\python.exe -m src.models.phase4 --config configs/phase4.yaml --stage status --of screen
Get-Content data\interim\phase4\screen\progress.log -Tail 5 -Wait     # live view; Ctrl+C leaves the view only
```
`status` prints "k/N tasks done", whether the process is running (with its PID), and the last log lines. The ETA in the log is conservative, because the slowest tasks run first.

**Stop.** Press Ctrl+C in the running window, or run `Stop-Process -Id <PID shown by status>`. Finished tasks are kept. A task that was in progress is lost and simply runs again on resume.

**Resume.** Run the same start command again. Finished tasks are skipped. This also works after a reboot or a crash.

**Finish.** When every task is done, the process writes the results.csv rows once and, for the screen, `reports/tables/phase4_screen_rank.csv` and `phase4_finalists.csv`. Then run `--stage tables` to build the tables and the figure.

**Checkpoint 4b audit** (read-only, about 30 s): checks that every finals task is present exactly once, consistent and paired, that the reused L1 tasks match, and that test_log.csv is unchanged since `v1.0-adamo-comparison`:
```
.\.venv\Scripts\python.exe -m src.evaluation.phase4_audit --config configs/phase4.yaml
```

**Two notes for the laptop.**
- Keep it plugged in. Sleep pauses the run; a restart stops it (resume as above).
- Do not start the same stage twice: a lock file makes the second process refuse.

## Reports

- [reports/REVIEW_PACKET.md](reports/REVIEW_PACKET.md): the reviewer's entry point at each checkpoint.
- [reports/REPORT.md](reports/REPORT.md): the thesis chapter (final results); [reports/DEFENSE_NOTES.md](reports/DEFENSE_NOTES.md); [reports/FIGURE_MAP.md](reports/FIGURE_MAP.md).
- [reports/PHASE1_REPORT.md](reports/PHASE1_REPORT.md): reproduction and the L0–L3 ladder; [reports/PHASE2_REPORT.md](reports/PHASE2_REPORT.md): algorithm comparison and Stage C.
- [reports/PAPER_SPEC.md](reports/PAPER_SPEC.md), [reports/DATA_AUDIT.md](reports/DATA_AUDIT.md), [reports/ASSUMPTIONS.md](reports/ASSUMPTIONS.md), [reports/DECISIONS.md](reports/DECISIONS.md).

## Data licence and attribution

The files in `data/interim/` and `data/processed/` are derived from the dataset *"Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation Field Trial (Arnesano, Apulia, Italy, 2025)"*, version 1.0, Mendeley Data, released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** licence, as stated in the dataset README §9 (our copy contains no `LICENSE.txt`). Full attribution, the licence link and the list of our changes: **[data/README.md](data/README.md)**. The dataset accompanies Adamo, Colizzi, Dimauro, Guerriero and Lomonte, "Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions", *Smart Agricultural Technology* 15 (2026) 102558. Our derived files (cleaning, features, splits, predictions) are changes made by this project. The dataset README's contributor list and DOI were still placeholders in our copy; complete the credit line with them before any public release.
