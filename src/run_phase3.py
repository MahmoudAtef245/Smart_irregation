"""Run Phase 3 end to end (R-28 ... R-39; DECISIONS D-30 ... D-38).

Steps: the single guarded test run (refused if phase_tag 'phase3' is already in reports/test_log.csv) ->
analysis from the saved prediction files -> learning curve on the validation split -> post-refit water check
(R-39, train + validation rows only) -> model cards.
After the one test run exists, re-running this command skips the run (the guard) and regenerates
every table, figure and card from the saved files.

Usage::

    python -m src.run_phase3 --config configs/phase3.yaml
"""
from __future__ import annotations

import argparse

from src.evaluation import phase3_analysis, water_check_refit
from src.evaluation.runlog import test_already_logged
from src.models import model_cards, phase3
from src.utils import load_config


def main(argv: list[str] | None = None) -> None:
    """Run (once) and analyse Phase 3."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase3.yaml")
    args = ap.parse_args(argv)
    c = ["--config", args.config]
    cfg = load_config(args.config)
    if test_already_logged(cfg["paths"]["test_log_csv"], cfg["phase3_tag"]):
        print("The Phase 3 test run is already in test_log.csv: not re-run (R-32). Regenerating outputs from files.")
    else:
        phase3.main(c)
    phase3_analysis.main(c + ["--stage", "analyse"])
    phase3_analysis.main(c + ["--stage", "learning"])
    water_check_refit.main(c)
    model_cards.main(c)


if __name__ == "__main__":
    main()
