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
| 1: reproduce Adamo | *(added at Checkpoint 1)* | |
| 2: compare algorithms | *(added at Checkpoint 2)* | |
| 3: final evaluation | *(added at Checkpoint 3)* | |

Tests: `.\.venv\Scripts\python.exe -m pytest tests` (split and feature tests arrive with the Phase-1 code).

## Reports

- [reports/REVIEW_PACKET.md](reports/REVIEW_PACKET.md): the reviewer's entry point at each checkpoint.
- [reports/PAPER_SPEC.md](reports/PAPER_SPEC.md), [reports/DATA_AUDIT.md](reports/DATA_AUDIT.md), [reports/ASSUMPTIONS.md](reports/ASSUMPTIONS.md), [reports/DECISIONS.md](reports/DECISIONS.md).
