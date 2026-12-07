"""Run Phase 2 end to end (validation only; the test set is never loaded).

Steps: R-20 event-response figure and water-effect estimate -> F1 engineered features ->
R-14 low-data check -> Stage-A timing pilot -> Stage A -> Stage B -> tables and figures ->
Stage C (R-24): water-timing inputs, lag effects and response curve, the fixed Stage C run list,
the R-25 water check of every configuration, the roles and the Phase 3 list (Checkpoint 2.5).
Each (configuration, sector) task is cached in data/interim/phase2/, so a re-run resumes.

Usage::

    python -m src.run_phase2 --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse

from src.evaluation import water_check, water_effect
from src.features import engineered, water_timing
from src.models import phase2, phase2_final


def main(argv: list[str] | None = None) -> None:
    """Run every Phase-2 step."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    c = ["--config", args.config]
    water_effect.main(c + ["--stage", "explore"])
    water_effect.main(c + ["--stage", "estimate"])
    engineered.main(c)
    for stage in ("lowdata", "pilot", "A", "B"):
        phase2.main(c + ["--stage", stage])
    water_timing.main(c)
    water_effect.main(c + ["--stage", "lags"])
    phase2.main(c + ["--stage", "C"])
    water_check.main(c)
    phase2_final.main(c)


if __name__ == "__main__":
    main()
