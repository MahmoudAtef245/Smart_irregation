"""Run Phase 1 end to end, except the one-time test evaluation.

Steps: build Track M (fault rule, 24-h target) -> lock the option-C split -> ladder L0-L3
(results appended to reports/results.csv, tables and figures written) -> F1-definition diagnostic.

The single Phase-1 test evaluation is deliberately NOT part of this command (rule 2). It runs once with
``python -m src.models.ladder --config configs/phase1.yaml --stage test`` and refuses a second run.

Usage::

    python -m src.run_phase1 --config configs/phase1.yaml
"""
from __future__ import annotations

import argparse

from src.data import build_trackm, split
from src.evaluation import f1_variants
from src.models import ladder


def main(argv: list[str] | None = None) -> None:
    """Run every Phase-1 step that may be repeated."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase1.yaml")
    args = ap.parse_args(argv)
    build_trackm.main(["--config", args.config])
    split.main(["--config", args.config])
    ladder.main(["--config", args.config, "--stage", "ladder"])
    f1_variants.main(["--config", args.config])


if __name__ == "__main__":
    main()
