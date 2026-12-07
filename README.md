# FarmGuard-IS: beating the Adamo et al. (2026) soil-moisture model

Graduation project, AquaGuard Egypt (Smart Irrigation). Rules and plan: [CLAUDE.md](CLAUDE.md).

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

Tests: `.\.venv\Scripts\python.exe -m pytest tests`. They cover the 24-h target builder, the split (order, 24-h gaps, pooled exclusion, purging) and no future data in the features.

Phase-1 steps one by one (what `src.run_phase1` runs):
```powershell
.\.venv\Scripts\python.exe -m src.data.build_trackm --config configs/phase1.yaml    # Track M + fault rule
.\.venv\Scripts\python.exe -m src.data.split --config configs/phase1.yaml           # option-C split (deterministic)
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage ladder
.\.venv\Scripts\python.exe -m src.evaluation.f1_variants --config configs/phase1.yaml
.\.venv\Scripts\python.exe -m src.models.ladder --config configs/phase1.yaml --stage tables  # rebuild tables from the logs only
```

## Reports

- [reports/REVIEW_PACKET.md](reports/REVIEW_PACKET.md): the reviewer's entry point at each checkpoint.
- [reports/REPORT.md](reports/REPORT.md): the thesis chapter (final results); [reports/DEFENSE_NOTES.md](reports/DEFENSE_NOTES.md); [reports/FIGURE_MAP.md](reports/FIGURE_MAP.md).
- [reports/PHASE1_REPORT.md](reports/PHASE1_REPORT.md): reproduction and the L0–L3 ladder; [reports/PHASE2_REPORT.md](reports/PHASE2_REPORT.md): algorithm comparison and Stage C.
- [reports/PAPER_SPEC.md](reports/PAPER_SPEC.md), [reports/DATA_AUDIT.md](reports/DATA_AUDIT.md), [reports/ASSUMPTIONS.md](reports/ASSUMPTIONS.md), [reports/DECISIONS.md](reports/DECISIONS.md).

## Data licence and attribution

The files in `data/interim/` and `data/processed/` are derived from the dataset *"Soil Moisture, Irrigation Actuator and Weather Dataset from a Multi-Sector Precision-Irrigation Field Trial (Arnesano, Apulia, Italy, 2025)"*, version 1.0, Mendeley Data, released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** licence, as stated in the dataset README §9 (our copy contains no `LICENSE.txt`). Full attribution, the licence link and the list of our changes: **[data/README.md](data/README.md)**. The dataset accompanies Adamo, Colizzi, Dimauro, Guerriero and Lomonte, "Empirical decision model learning for multi-sector greenhouse irrigation under water supply restrictions", *Smart Agricultural Technology* 15 (2026) 102558. Our derived files (cleaning, features, splits, predictions) are changes made by this project. The dataset README's contributor list and DOI were still placeholders in our copy; complete the credit line with them before any public release.
