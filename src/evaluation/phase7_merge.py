"""Phase 7: merge and validate the output zip(s) brought back from Kaggle / Colab; reproduction gate.

    python -m src.evaluation.phase7_merge --config configs/phase7.yaml --zip phase7_gate_S3.zip [more.zip ...]
           [--expect gate_S3 gate_S2] [--gate]

From step 7.5 on (P7-D25) every merge names its record file: ``--store s75`` or ``--store purge``
(``phase7.record_files``). The main file (steps 7.1-7.3, frozen at ``phase7.frozen_main``) is never written again
(also refused without ``--store``, the old default),
and a key that exists in any other record file is refused. ``--expect-seeds 47 48 49 50 51`` sets the seeds of
``full:`` expectations (default: seeds 42-46).

Steps (nothing is trained):
1. Read ``L0/tasks.jsonl`` from every zip (or folder) and the already merged ``data/interim/phase7/L0/tasks.jsonl``.
2. Validate: every line is a complete record; no key twice (identical repeats are reported and refused unless
   ``--allow-identical-repeats``); every expected task of the ``--expect`` chunks present; one commit, one Python
   version and one set of package versions across all records; every record's outer test indices equal
   ``phase4.outer_folds`` for its (sector, seed, fold); predictions finite and as long as the test fold.
3. Write the merged records (new file) and, per task, ``pred/<key>.npz`` (te, p) in the Phase 4 format.
4. ``--gate``: compare the Phase 7 records of every configuration that has a ``phase4_record`` (D = ET-level-F1,
   F = XGB-level-F1) with ``data/interim/phase4/L0``: same test rows, same tuned hyperparameters, max |Δ prediction|
   and |Δ metric| per fold -> reports/tables/phase7_gate.csv and a verdict per configuration.
"""
from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluation.metrics import METRICS
from src.models import phase4
import subprocess

from src.models.phase7 import chunk_tasks, get_data, read_records, task_key, tasks_from
from src.utils import PROJECT_ROOT, load_config

GATE_METRICS = [m for m in METRICS if m != "n"]


def _records_from(src: Path, level: str) -> tuple[list[dict], int, str]:
    """Records of one zip or folder (the ``<level>/tasks.jsonl`` inside it, at any depth)."""
    if src.is_dir():
        files = sorted(src.rglob(f"{level}/tasks.jsonl"))
        tmp = None
    else:
        tmp = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(src) as z:
            z.extractall(tmp.name)
        files = sorted(Path(tmp.name).rglob(f"{level}/tasks.jsonl"))
    if len(files) != 1:
        raise SystemExit(f"{src}: expected exactly one {level}/tasks.jsonl, found {len(files)}")
    recs, bad = read_records(files[0])
    raw_lines = [x for x in files[0].read_text(encoding="utf-8").splitlines() if x.strip()]
    if tmp is not None:
        tmp.cleanup()
    return recs, bad + (len(raw_lines) - bad - len(recs)), str(src)


def _same_result(a: dict, b: dict) -> bool:
    return a["params"] == b["params"] and a["te"] == b["te"] and a["p"] == b["p"]


def validate(cfg: dict, recs: list[dict], expect: list[str], allow_identical_repeats: bool,
             expect_seeds: list[int] | None = None) -> list[str]:
    """Problems found (an empty list = valid). Duplicates are checked by the caller before de-duplication."""
    errs: list[str] = []
    # one environment across tasks: Python and every package version identical; commits may differ only if
    # no file under src/ differs between them (a later chunk may come from a commit that only adds config chunks)
    for k in ("python", "versions"):
        vals = {json.dumps(r.get("env", {}).get(k), sort_keys=True) for r in recs}
        if len(vals) > 1:
            errs.append(f"env '{k}' differs across tasks: {sorted(vals)[:4]}")
        if vals == {"null"}:
            errs.append(f"env '{k}' missing from the records")
    commits = sorted({str(r.get("env", {}).get("commit")) for r in recs})
    if "None" in commits or "nogit" in commits:
        errs.append("a record has no code commit")
    for c in commits[1:]:
        diff = subprocess.run(["git", "diff", "--name-only", commits[0], c, "--", "src"], cwd=PROJECT_ROOT,
                              capture_output=True, text=True)
        if diff.returncode != 0 or diff.stdout.strip():
            errs.append(f"records come from commits {commits[0]} and {c}, whose src/ differs: {diff.stdout.split()}"
                        + (f" ({diff.stderr.strip()})" if diff.returncode else ""))
    # expected tasks
    keys = {r["key"] for r in recs}
    for ch in expect:
        if ch.startswith("full:"):                 # full:A,B -> every sector, seed 42-46, fold of A and B
            spec = {"configs": ch[5:].split(",")} | ({"seeds": expect_seeds} if expect_seeds else {})
            exp = tasks_from(cfg, spec, ch)
        else:
            exp = chunk_tasks(cfg, ch)
        miss = [task_key(t["cid"], t["s"], t["seed"], t["fold"]) for t in exp]
        miss = [k for k in miss if k not in keys]
        if miss:
            errs.append(f"chunk {ch}: {len(miss)} missing tasks, e.g. {miss[:3]}")
    # folds and predictions
    folds: dict[tuple, list] = {}
    for r in recs:
        fk = (r["sector"], r["seed"])
        if fk not in folds:
            folds[fk] = phase4.outer_folds(cfg, get_data(cfg, r["sector"], "F0"), r["seed"], False)
        te = folds[fk][r["fold"]][1]
        if not np.array_equal(np.asarray(r["te"]), te):
            errs.append(f"{r['key']}: outer test rows differ from phase4.outer_folds")
        p = np.asarray(r["p"], dtype=float)
        if len(p) != len(te) or not np.all(np.isfinite(p)):
            errs.append(f"{r['key']}: predictions missing or not finite")
        if r["kind"] == "tune" and r["n_trials"] < r["trials_designed"]:
            errs.append(f"{r['key']}: {r['n_trials']}/{r['trials_designed']} trials")
        if r["kind"] == "tune" and any("inner_f1" not in t.get("user_attrs", {}) for t in r["trials"]
                                       if t["state"] == "COMPLETE" and np.isfinite(t["value"])):
            errs.append(f"{r['key']}: a complete trial has no inner F1 record")
    return errs


FROZEN_MAIN = PROJECT_ROOT / "data" / "interim" / "phase7" / "L0" / "tasks.jsonl"     # P7-D25


def store_dir(cfg: dict, store: str) -> Path:
    """Folder of one step's record file (P7-D25); the frozen main file is refused."""
    files = cfg["phase7"]["record_files"]
    if store == "main":
        raise SystemExit(f"the main record file is frozen at {cfg['phase7']['frozen_main']} (P7-D25); use another --store")
    if store not in files:
        raise SystemExit(f"unknown --store {store}; known: {sorted(files)}")
    return (PROJECT_ROOT / cfg["phase7"]["out_dir"] / files[store]).parent


def keys_elsewhere(cfg: dict, target: Path) -> set[str]:
    """Task keys of every other record file (P7-D25: keys are unique across all record files)."""
    out: set[str] = set()
    for f in cfg["phase7"].get("record_files", {}).values():
        p = PROJECT_ROOT / cfg["phase7"]["out_dir"] / f
        if p.exists() and p.resolve() != target.resolve():
            out |= {r["key"] for r in read_records(p)[0]}
    return out


def merge(cfg: dict, sources: list[Path], expect: list[str], allow_identical_repeats: bool = False,
          store: str | None = None, expect_seeds: list[int] | None = None) -> list[dict]:
    level = cfg["phase7"]["level"]
    d = store_dir(cfg, store) if store else PROJECT_ROOT / cfg["phase7"]["out_dir"] / level
    if (d / "tasks.jsonl").resolve() == FROZEN_MAIN.resolve():
        raise SystemExit(f"{FROZEN_MAIN} is frozen at {cfg['phase7'].get('frozen_main')} (P7-D25); give --store s75 or purge")
    old, bad_old = read_records(d / "tasks.jsonl")
    if bad_old:
        raise SystemExit(f"{d / 'tasks.jsonl'}: {bad_old} unreadable lines")
    allrecs: list[tuple[str, dict]] = [("merged", r) for r in old]
    for s in sources:
        recs, bad, name = _records_from(Path(s), level)
        print(f"{name}: {len(recs)} records, {bad} unreadable or repeated lines")
        if bad:
            raise SystemExit(f"{name}: {bad} unreadable or repeated lines in tasks.jsonl")
        allrecs += [(name, r) for r in recs]
    by_key: dict[str, list[tuple[str, dict]]] = {}
    for src, r in allrecs:
        by_key.setdefault(r["key"], []).append((src, r))
    dup = {k: v for k, v in by_key.items() if len(v) > 1}
    errs = []
    for k, v in dup.items():
        same = all(_same_result(v[0][1], x[1]) for x in v[1:])
        if not (same and allow_identical_repeats):
            errs.append(f"duplicate task {k} in {[x[0] for x in v]} ({'identical' if same else 'DIFFERENT'} results)")
    recs = [v[0][1] for v in by_key.values()]
    clash = sorted({r["key"] for r in recs} & keys_elsewhere(cfg, d / "tasks.jsonl"))
    if clash:
        errs.append(f"{len(clash)} keys already exist in another record file, e.g. {clash[:3]}")
    errs += validate(cfg, recs, expect, allow_identical_repeats, expect_seeds)
    if errs:
        raise SystemExit("MERGE REFUSED:\n  " + "\n  ".join(errs))
    d.mkdir(parents=True, exist_ok=True)
    (d / "pred").mkdir(exist_ok=True)
    tmp = d / "tasks.jsonl.tmp"
    with tmp.open("w", encoding="utf-8") as fh:
        for r in sorted(recs, key=lambda x: x["key"]):
            fh.write(json.dumps(r) + "\n")
    tmp.replace(d / "tasks.jsonl")
    for r in recs:
        np.savez_compressed(d / "pred" / f"{r['key']}.npz", te=np.asarray(r["te"]), p=np.asarray(r["p"], float))
    print(f"merged: {len(recs)} records in {d / 'tasks.jsonl'}; environment: "
          + json.dumps({k: recs[0]['env'].get(k) for k in ('commit', 'python', 'cpu_count', 'workers')}))
    return recs


def gate(cfg: dict, recs: list[dict]) -> pd.DataFrame:
    """Reproduction gate: Phase 7 vs Phase 4 L0, per fold (P7-D05)."""
    p4 = phase4.read_tasks(cfg, "L0").set_index("key")
    p4dir = cfg["paths"]["interim_dir"] / "phase4" / "L0" / "pred"
    rows = []
    for r in sorted(recs, key=lambda x: x["key"]):
        ref = cfg["phase7"]["configs"][r["config"]].get("phase4_record")
        if not ref:
            continue
        k4 = phase4.task_key({"algo": ref[0], "target": ref[1], "fs": ref[2], "s": r["sector"],
                              "seed": r["seed"], "fold": r["fold"]})
        q = p4.loc[k4]
        z = np.load(p4dir / f"{k4}.npz")
        p7 = np.asarray(r["p"], float)
        same_te = bool(np.array_equal(z["te"], np.asarray(r["te"])))
        rows.append({"config": r["config"], "phase4_key": k4, "sector": r["sector"], "seed": r["seed"],
                     "fold": r["fold"], "same_test_rows": same_te, "same_params": q["params"] == r["params"],
                     "max_abs_pred_diff": float(np.max(np.abs(z["p"] - p7))) if same_te else np.nan,
                     **{f"absdiff_{m}": abs(float(q[m]) - float(r[m])) for m in GATE_METRICS},
                     "phase4_params": json.dumps(q["params"], sort_keys=True),
                     "phase7_params": json.dumps(r["params"], sort_keys=True),
                     "phase7_commit": r["env"].get("commit"), "phase7_python": r["env"].get("python")})
    g = pd.DataFrame(rows)
    if g.empty:
        print("gate: no Phase 7 record of a configuration with a Phase 4 counterpart")
        return g
    g["identical"] = g["same_test_rows"] & g["same_params"] & (g["max_abs_pred_diff"] == 0) & \
        (g[[f"absdiff_{m}" for m in GATE_METRICS]].max(axis=1) == 0)
    g.to_csv(cfg["paths"]["tables_dir"] / "phase7_gate.csv", index=False)
    for (c, s), x in g.groupby(["config", "sector"]):
        print(f"gate {c} S{s}: {int(x['identical'].sum())}/{len(x)} folds identical; max |Δ pred| = "
              f"{x['max_abs_pred_diff'].max():.3g}; params equal in {int(x['same_params'].sum())}/{len(x)} folds")
    for c, x in g.groupby("config"):
        print(f"GATE {c}: {'PASSED (identical)' if x['identical'].all() else 'NOT IDENTICAL'} over {len(x)} folds")
    return g


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--zip", nargs="*", default=[], help="output zip(s) or folders from Kaggle / Colab")
    ap.add_argument("--expect", nargs="*", default=[], help="chunks that must be complete after the merge: chunk names of configs/phase7.yaml, "
                         "or full:A,B for every sector, seed and fold of A and B")
    ap.add_argument("--allow-identical-repeats", action="store_true")
    ap.add_argument("--store", default=None, help="record file to write (phase7.record_files, not main; P7-D25)")
    ap.add_argument("--expect-seeds", nargs="*", type=int, default=None, help="seeds of full: expectations")
    ap.add_argument("--gate", action="store_true", help="compare with the Phase 4 L0 records")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    recs = merge(cfg, [Path(x) for x in a.zip], a.expect, a.allow_identical_repeats, a.store, a.expect_seeds)
    if a.gate:
        gate(cfg, recs)


if __name__ == "__main__":
    main()
