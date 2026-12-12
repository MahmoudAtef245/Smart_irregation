"""Record-level append-only check of the merged Phase 7 task records.

``phase7_merge`` rewrites ``data/interim/phase7/L0/tasks.jsonl`` sorted by task key, so an older committed
version is not a byte prefix of the current file. This check states the property that does hold and matters:
every record of an older committed version is present in the current file, field for field identical
(compared as parsed JSON, so key order and whitespace do not matter), and no key appears twice.

    python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from src.utils import PROJECT_ROOT

REL = "data/interim/phase7/L0/tasks.jsonl"


def records_at(commit: str) -> list[dict]:
    """Records of the committed tasks.jsonl at ``commit``."""
    txt = subprocess.run(["git", "show", f"{commit}:{REL}"], cwd=PROJECT_ROOT, capture_output=True, check=True,
                         text=True, encoding="utf-8").stdout
    return [json.loads(line) for line in txt.splitlines() if line.strip()]


def check(commits: list[str], current: Path) -> bool:
    """True if every record of every given commit is in ``current`` unchanged and keys are unique."""
    cur = [json.loads(line) for line in current.read_text(encoding="utf-8").splitlines() if line.strip()]
    by = {}
    dup = 0
    for r in cur:
        dup += r["key"] in by
        by.setdefault(r["key"], r)
    ok = dup == 0
    print(f"current: {len(cur)} records, {dup} duplicate keys")
    for c in commits:
        old = records_at(c)
        missing = [r["key"] for r in old if r["key"] not in by]
        changed = [r["key"] for r in old if r["key"] in by and by[r["key"]] != r]
        print(f"{c}: {len(old)} records; missing in current {len(missing)}; changed {len(changed)}"
              + (f" e.g. {(missing + changed)[:3]}" if missing or changed else ""))
        ok &= not missing and not changed
    print("RECORD-LEVEL APPEND-ONLY: " + ("yes" if ok else "NO"))
    return ok


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", nargs="+", required=True, help="commits whose committed records must be preserved")
    ap.add_argument("--current", default=str(PROJECT_ROOT / REL))
    a = ap.parse_args(argv)
    if not check(a.since, Path(a.current)):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
