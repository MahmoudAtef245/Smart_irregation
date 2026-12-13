"""Record-level append-only check of the merged Phase 7 task records.

``phase7_merge`` rewrites ``data/interim/phase7/L0/tasks.jsonl`` sorted by task key, so an older committed
version is not a byte prefix of the current file. This check states the property that does hold and matters:
every record of an older committed version is present in the current file, field for field identical
(compared as parsed JSON, so key order and whitespace do not matter), and no key appears twice.

    python -m src.evaluation.phase7_records_check --since 434c5e3 2a248fd [--all-files] [--sizes]

P7-D25 (2026-12-13) adds two checks:
- ``--all-files``: the main file is byte-identical (after git's line-ending filter) to its blob at
  ``phase7.frozen_main``; every record file (``phase7.record_files``) is readable, and no task key appears twice
  within or across files.
- ``--sizes``: no file of the HEAD tree and no staged file is larger than ``phase7.max_file_mb`` MB.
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


def check_all_files() -> bool:
    """P7-D25: frozen main file unchanged; keys unique within and across every record file."""
    from src.evaluation.phase7_store import record_files
    from src.utils import load_config
    cfg = load_config(PROJECT_ROOT / "configs/phase7.yaml")
    fz = cfg["phase7"]["frozen_main"]
    blob = _git("rev-parse", f"{fz}:{REL}")
    now = _git("hash-object", REL)
    ok = blob == now
    print(f"main record file vs its blob at {fz}: {'identical' if ok else 'CHANGED'} ({now[:12]})")
    seen: dict[str, str] = {}
    dup = 0
    for name, f in record_files(cfg).items():
        n = 0
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            k = json.loads(line)["key"]
            n += 1
            if k in seen:
                dup += 1
                print(f"  duplicate key {k} in {seen[k]} and {name}")
            seen[k] = name
        print(f"{name}: {n} records ({f.relative_to(PROJECT_ROOT)}, {f.stat().st_size / 2**20:.1f} MiB on disk)")
    print(f"all record files: {len(seen)} records, {dup} duplicate keys")
    ok &= dup == 0
    print("ALL RECORD FILES: " + ("OK" if ok else "NOT OK"))
    return ok


def check_sizes() -> bool:
    """P7-D25: no file in the HEAD tree or the index above phase7.max_file_mb MB."""
    from src.utils import load_config
    lim = float(load_config(PROJECT_ROOT / "configs/phase7.yaml")["phase7"]["max_file_mb"]) * 1e6
    sizes: dict[str, int] = {}
    for line in _git("ls-tree", "-r", "-l", "HEAD").splitlines():
        meta, path = line.split("\t", 1)
        sizes[path] = int(meta.split()[3])
    staged = [x for x in _git("diff", "--cached", "--name-only", "--diff-filter=AM").splitlines() if x]
    for path in staged:
        sizes[path] = int(_git("cat-file", "-s", f":{path}"))
    big = {k: v for k, v in sizes.items() if v > lim}
    top = max(sizes.items(), key=lambda x: x[1])
    print(f"files checked: {len(sizes)} (HEAD tree + {len(staged)} staged); largest {top[0]} {top[1] / 1e6:.1f} MB; "
          f"limit {lim / 1e6:.0f} MB")
    for k, v in big.items():
        print(f"  OVER THE LIMIT: {k} {v / 1e6:.1f} MB")
    print("FILE SIZES: " + ("OK" if not big else "NOT OK"))
    return not big


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, check=True, text=True,
                          encoding="utf-8").stdout.strip()


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", nargs="+", required=True, help="commits whose committed records must be preserved")
    ap.add_argument("--current", default=str(PROJECT_ROOT / REL))
    ap.add_argument("--all-files", action="store_true", help="P7-D25: frozen main file and keys across all files")
    ap.add_argument("--sizes", action="store_true", help="P7-D25: no file above phase7.max_file_mb")
    a = ap.parse_args(argv)
    ok = check(a.since, Path(a.current))
    if a.all_files:
        ok &= check_all_files()
    if a.sizes:
        ok &= check_sizes()
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
