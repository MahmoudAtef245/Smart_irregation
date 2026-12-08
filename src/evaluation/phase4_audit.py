"""Checkpoint 4b audit of the raw R-51 chain results (no model is fitted, nothing is re-run).

Checks, for each chain step (robust_first L1, final L0, robust_top2 L1):
    (a) completeness: every expected (configuration, sector, seed, outer fold) key appears exactly once in the
        raw task file, with finite metrics, the designed trials, no re-run, and a prediction file whose test
        indices equal the recorded fold and whose recomputed metrics equal the record;
        the 5 outer test folds of every (configuration, sector, seed) partition the sector's rows.
    (b) reuse: the step-3 tasks already finished by step 1 (shared L1 task file) are identified; their task
        specification, seeds and outer-fold assignments are recomputed with the current code and data and
        compared with what was recorded; the SHA-256 of every data file they read is compared with the
        R-48 manifest, and file modification times are compared with the chain start.
    (c) reports/test_log.csv is unchanged since tag v1.0-adamo-comparison.

Writes reports/tables/phase4_4b_audit.csv (one row per check), phase4_4b_audit_tasks.csv (per step) and
phase4_4b_reuse.csv (the reused tasks). Usage:
    python -m src.evaluation.phase4_audit --config configs/phase4.yaml
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluation.metrics import regression_and_class_metrics
from src.models.phase4 import (CHAIN, REPRO, STAGE_LEVEL, _data, chain_log, outer_folds, stage_dir, stage_tasks,
                               task_key)
from src.utils import load_config

METRIC_KEYS = ["MAE", "RMSE", "R2", "F1_macro", "Accuracy", "max_abs_err", "bias"]


def raw_lines(cfg: dict, level: str) -> list[dict]:
    """Every record of a level's task file, in file order (no de-duplication)."""
    out = []
    for i, line in enumerate((stage_dir(cfg, level) / "tasks.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        r = json.loads(line)
        r["_line"] = i
        out.append(r)
    return out


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def chain_times(cfg: dict) -> dict[str, datetime]:
    """Start / end time of the chain and of each step, from the chain log."""
    t = {}
    for line in chain_log(cfg).read_text(encoding="utf-8").splitlines():
        ts = datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S")
        msg = line[21:]
        if msg.startswith("CHAIN START"):
            t["chain_start"] = ts
        elif msg.startswith("STEP") and msg.endswith("start"):
            t[f"step{msg.split()[1]}_start"] = ts
        elif msg.startswith("STEP") and msg.endswith("done"):
            t[f"step{msg.split()[1]}_end"] = ts
        elif msg.startswith("CHAIN DONE"):
            t["chain_end"] = ts
    return t


def completeness(cfg: dict) -> tuple[pd.DataFrame, list[dict]]:
    """Check (a) for every chain step; returns a per-step summary and the list of problems found."""
    rows, problems = [], []
    lines = {lv: raw_lines(cfg, lv) for lv in {STAGE_LEVEL[s] for s in CHAIN}}
    for i, st in enumerate(CHAIN, 1):
        level = STAGE_LEVEL[st]
        tasks = stage_tasks(cfg, st)
        want = [task_key(t) for t in tasks]
        cnt = Counter(r["key"] for r in lines[level])
        rec = {r["key"]: r for r in lines[level]}
        missing = [k for k in want if cnt[k] == 0]
        dup = [k for k in want if cnt[k] > 1]
        nonfinite, trials_short, reruns, pred_bad, metric_bad = [], [], [], [], []
        for t in tasks:
            k = task_key(t)
            if k not in rec:
                continue
            r = rec[k]
            if not all(np.isfinite(float(r[m])) for m in METRIC_KEYS):
                nonfinite.append(k)
            if r["n_trials"] != r["trials_designed"]:
                trials_short.append(k)
            if r.get("rerun", 0):
                reruns.append(k)
            z = np.load(stage_dir(cfg, level) / "pred" / f"{k}.npz")
            data = _data(cfg, t["s"], t["fs"])
            if len(z["te"]) != r["test_rows"] or not np.all(np.isfinite(z["p"])):
                pred_bad.append(k)
                continue
            met = regression_and_class_metrics(data["y"][z["te"]], z["p"], cfg["thresholds"][t["s"]])
            if any(abs(met[m] - float(r[m])) > 1e-9 for m in METRIC_KEYS):
                metric_bad.append(k)
        # the 5 outer test folds of each (configuration, sector, seed) must partition the sector's rows
        part_bad = []
        units = {(t["algo"], t["target"], t["fs"], t["s"], t["seed"]) for t in tasks}
        for a, g, fs, s, seed in sorted(units):
            idx = np.concatenate([np.load(stage_dir(cfg, level) / "pred" /
                                          f"{task_key({'algo': a, 'target': g, 'fs': fs, 's': s, 'seed': seed, 'fold': f})}.npz")["te"]
                                  for f in range(cfg["cv"]["n_splits"])])
            if not np.array_equal(np.sort(idx), np.arange(len(_data(cfg, s, fs)["y"]))):
                part_bad.append((a, g, fs, s, seed))
        # paired design (R-45): every configuration of the step has the same outer test fold per (sector, seed, fold)
        unpaired = []
        for (s, seed, f) in sorted({(t["s"], t["seed"], t["fold"]) for t in tasks}):
            tes = [np.load(stage_dir(cfg, level) / "pred" / f"{task_key(t)}.npz")["te"] for t in tasks
                   if (t["s"], t["seed"], t["fold"]) == (s, seed, f)]
            if not all(np.array_equal(tes[0], x) for x in tes[1:]):
                unpaired.append((s, seed, f))
        extra =sorted(set(rec) - set().union(*[{task_key(t) for t in stage_tasks(cfg, s_)}
                                                 for s_ in CHAIN if STAGE_LEVEL[s_] == level]))
        confs = sorted({(t["algo"], t["target"], t["fs"]) for t in tasks})
        rows.append({"step": i, "stage": st, "level": level, "expected_tasks": len(want), "found": len(want) - len(missing),
                     "missing": len(missing), "duplicated": len(dup), "nonfinite_metric": len(nonfinite),
                     "trials_below_designed": len(trials_short), "reruns": len(reruns),
                     "pred_file_problems": len(pred_bad), "metric_recompute_mismatch": len(metric_bad),
                     "units": len(units), "units_folds_not_partition": len(part_bad), "test_folds_not_paired": len(unpaired),
                     "records_in_file_not_in_any_step": len(extra),
                     "configurations": "; ".join("-".join(c) for c in confs)})
        for name, lst in (("missing", missing), ("duplicated", dup), ("nonfinite", nonfinite),
                          ("trials_below_designed", trials_short), ("rerun", reruns), ("pred_file", pred_bad),
                          ("metric_mismatch", metric_bad), ("not_partition", part_bad), ("unpaired", unpaired), ("extra", extra)):
            problems += [{"step": i, "problem": name, "item": str(x)} for x in lst]
    return pd.DataFrame(rows), problems


def reuse(cfg: dict) -> tuple[pd.DataFrame, dict]:
    """Check (b): the step-3 tasks finished at step 1, recomputed against the current code, config and data."""
    tm = chain_times(cfg)
    lines = raw_lines(cfg, "L1")
    first = {task_key(t): t for t in stage_tasks(cfg, "robust_first")}
    third = {task_key(t): t for t in stage_tasks(cfg, "robust_top2")}
    shared = sorted(set(first) & set(third))
    # which lines were written by which step: the step boundary is the number of step-1 tasks (written first)
    n1 = len(first)
    step_of = {r["key"]: (1 if r["_line"] <= n1 else 3) for r in lines}
    rows = []
    for k in shared:
        t1, t3 = first[k], third[k]
        r = next(x for x in lines if x["key"] == k)
        data = _data(cfg, t3["s"], t3["fs"])
        tr, te = outer_folds(cfg, data, t3["seed"], purge=True)[t3["fold"]]
        z = np.load(stage_dir(cfg, "L1") / "pred" / f"{k}.npz")
        rows.append({"key": k, "algo": r["algo"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                     "written_by_step": step_of[k], "file_line": r["_line"],
                     "task_spec_step1_equals_step3": t1 == t3,
                     "seed_matches": r["seed"] == t3["seed"],
                     "test_fold_equals_recomputed": bool(np.array_equal(z["te"], te)),
                     "train_rows_recorded": r["train_rows"], "train_rows_recomputed": int(len(tr)),
                     "train_rows_match": r["train_rows"] == len(tr), "test_rows_match": r["test_rows"] == len(te)})
    df = pd.DataFrame(rows)
    # data files read by the reused tasks (reproduction = F0 only: the published preprocessed files)
    man = pd.read_csv(cfg["paths"]["tables_dir"] / "phase4_dataset_manifest.csv").set_index("path")
    root = cfg["paths"]["dataset_root"]
    files = []
    for s in cfg["sectors"]:
        rel = f"02_processed_data/preprocessed/dataset_zone_{s}_preprocessed.csv"
        p = root / rel
        files.append({"file": rel, "sha256_now": sha256(p), "sha256_R48_manifest": man.loc[rel, "sha256_ours"],
                      "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(sep=" ", timespec="seconds")})
    fdf = pd.DataFrame(files)
    fdf["equal"] = fdf["sha256_now"] == fdf["sha256_R48_manifest"]
    fdf["mtime_before_chain_start"] = pd.to_datetime(fdf["mtime"]) < tm["chain_start"]
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "src", "configs"], capture_output=True,
                           text=True).stdout.strip()
    commit_t = subprocess.run(["git", "log", "-1", "--format=%ci", "HEAD"], capture_output=True, text=True).stdout.strip()
    info = {"shared_tasks": len(shared), "shared_algos": sorted(df["algo"].unique()) if len(df) else [],
            "all_written_by_step1": bool((df["written_by_step"] == 1).all()),
            "step3_new_lines": int(sum(1 for r in lines if r["_line"] > n1)),
            "step3_new_lines_reproduction": int(sum(1 for r in lines if r["_line"] > n1 and r["algo"] == REPRO)),
            "head": head, "head_commit_time": commit_t, "src_configs_uncommitted_changes": dirty or "none",
            "chain_start": str(tm["chain_start"]), "files": fdf}
    return df, info


def l0_l1_same_test_folds(cfg: dict) -> int:
    """Number of reproduction (sector, seed, fold) outer test folds that differ between L0 and L1 (purging
    removes training rows only, so it should be 0; then untrained persistence scores the same under L1)."""
    bad = 0
    for t in stage_tasks(cfg, "robust_first"):
        if t["algo"] != REPRO:
            continue
        k = task_key(t)
        a, b = (np.load(stage_dir(cfg, lv) / "pred" / f"{k}.npz") for lv in ("L0", "L1"))
        bad += int(not np.array_equal(a["te"], b["te"]))
    return bad


def test_log_check(cfg: dict) -> dict:
    """Check (c): reports/test_log.csv against tag v1.0-adamo-comparison."""
    p = "reports/test_log.csv"
    diff = subprocess.run(["git", "diff", "--stat", "v1.0-adamo-comparison", "--", p], capture_output=True, text=True).stdout
    st = subprocess.run(["git", "status", "--porcelain", "--", p], capture_output=True, text=True).stdout
    tagged = subprocess.run(["git", "show", f"v1.0-adamo-comparison:{p}"], capture_output=True, text=True).stdout
    now = Path(p).read_text(encoding="utf-8")
    return {"identical_to_tag": now == tagged and not diff.strip() and not st.strip(),
            "rows_now": len(pd.read_csv(p)), "rows_at_tag": len(tagged.strip().splitlines()) - 1,
            "commits_touching_since_tag": subprocess.run(["git", "log", "--oneline", "v1.0-adamo-comparison..HEAD", "--", p],
                                                         capture_output=True, text=True).stdout.strip() or "none"}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase4.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    T = cfg["paths"]["tables_dir"]
    summ, problems = completeness(cfg)
    summ.to_csv(T / "phase4_4b_audit_tasks.csv", index=False)
    print(summ.T.to_string())
    print("problems:", problems or "none")
    ru, info = reuse(cfg)
    ru.to_csv(T / "phase4_4b_reuse.csv", index=False)
    info["files"].to_csv(T / "phase4_4b_reuse_files.csv", index=False)
    print({k: v for k, v in info.items() if k != "files"})
    print(info["files"].to_string())
    print(ru.drop(columns=["key"]).describe(include="all").T[["count", "unique", "top", "freq"]].to_string())
    tl = test_log_check(cfg)
    print(tl)
    checks = [
        {"check": "a. every expected task present exactly once, finite metrics, full trials, no re-run, "
                  "prediction files consistent, folds partition the rows, identical (paired) outer test folds across configurations",
         "result": "pass" if not problems else f"FAIL ({len(problems)} problems)"},
        {"check": f"b. {info['shared_tasks']} step-3 tasks reused from step 1 ({', '.join(info['shared_algos'])})",
         "result": "pass" if (len(ru) and ru[["task_spec_step1_equals_step3", "seed_matches", "test_fold_equals_recomputed",
                                               "train_rows_match", "test_rows_match"]].all().all()
                              and info["all_written_by_step1"] and info["step3_new_lines_reproduction"] == 0
                              and info["files"][["equal", "mtime_before_chain_start"]].all().all()) else "FAIL"},
        {"check": "c. reports/test_log.csv identical to tag v1.0-adamo-comparison",
         "result": "pass" if tl["identical_to_tag"] else "FAIL"},
    ]
    nb = l0_l1_same_test_folds(cfg)
    checks.append({"check": "extra. L0 and L1 outer test folds identical (125 reproduction folds)",
                   "result": "pass" if nb == 0 else f"FAIL ({nb} differ)"})
    pd.DataFrame(checks).to_csv(T / "phase4_4b_audit.csv", index=False)
    print(pd.DataFrame(checks).to_string())
    if problems:
        pd.DataFrame(problems).to_csv(T / "phase4_4b_audit_problems.csv", index=False)


if __name__ == "__main__":
    main()
