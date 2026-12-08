"""Phase 5 purge check: do the recorded L1 training rows share any window with the test rows?

For every sector, seed (42-46) and outer fold of the recorded L1 protocol (ET-level-F1, F1 inputs), the
training and test rows are recomputed with the Phase 4 code (the 4b audit showed they equal the recorded
folds). Each row r has two windows, in clock time:

    input window   [in_start(r), t(r)]          in_start = min(timestamp of row r-23, t(r) - 26 h)   (D-43)
    target window  [t(r), t(row r+143)]         the 144 rows the published target averages, row r included

The check is independent of the purge rule: it compares every training row's input ("lag-feature") and
target windows with every test row's input and target windows (closed intervals; a shared timestamp is a
shared row), and counts training rows with an overlap, for each of the four pairings. As a control it also
applies the recorded rule (training information interval vs each test block's [first, last] timestamp),
which must give 0.

Nothing is trained. Usage:
    python -m src.evaluation.purge_check --config configs/phase4.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.models.phase4 import outer_folds, track_r_data
from src.utils import load_config

PAIRS = [("train target", "test target"), ("train target", "test input"),
         ("train input", "test target"), ("train input", "test input")]


def union(lo: np.ndarray, hi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Merge closed intervals [lo, hi] into a sorted, disjoint union."""
    o = np.argsort(lo)
    lo, hi = lo[o], hi[o]
    ulo, uhi = [lo[0]], [hi[0]]
    for a, b in zip(lo[1:], hi[1:]):
        if a <= uhi[-1]:
            uhi[-1] = max(uhi[-1], b)
        else:
            ulo.append(a)
            uhi.append(b)
    return np.array(ulo), np.array(uhi)


def overlaps(lo: np.ndarray, hi: np.ndarray, ulo: np.ndarray, uhi: np.ndarray) -> np.ndarray:
    """Boolean per interval [lo, hi]: does it intersect the disjoint sorted union?"""
    k = np.searchsorted(ulo, hi, side="right") - 1          # last union interval starting at or before hi
    ok = k >= 0
    out = np.zeros(len(lo), dtype=bool)
    out[ok] = uhi[k[ok]] >= lo[ok]
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase4.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    T = cfg["paths"]["tables_dir"]
    rows = []
    for s in cfg["sectors"]:
        data = track_r_data(cfg, s, "F1")
        ts = data["ts"].to_numpy()
        win = {"input": (data["info_start"], ts), "target": (ts, data["info_end"])}
        hours = lambda a, b: (b - a) / np.timedelta64(1, "h")             # noqa: E731
        for seed in cfg["seeds"]:
            for fold, (tr, te) in enumerate(outer_folds(cfg, data, seed, purge=True)):
                r = {"sector": s, "seed": seed, "fold": fold, "train rows": len(tr), "test rows": len(te)}
                # control: the recorded rule
                rec = np.zeros(len(tr), dtype=bool)
                for g in np.unique(data["groups"][te]):
                    tt = ts[te][data["groups"][te] == g]
                    rec |= (data["info_start"][tr] <= tt.max()) & (data["info_end"][tr] >= tt.min())
                r["recorded rule: overlapping train rows"] = int(rec.sum())
                any_ov = np.zeros(len(tr), dtype=bool)
                for a, b in PAIRS:
                    ulo, uhi = union(*(w[te] for w in win[b.split()[1]]))
                    ov = overlaps(*(w[tr] for w in win[a.split()[1]]), ulo, uhi)
                    r[f"{a} x {b}"] = int(ov.sum())
                    any_ov |= ov
                r["train rows with any overlap"] = int(any_ov.sum())
                r["% of train rows"] = round(100 * any_ov.mean(), 2)
                # how far the test target windows reach past their block (why the recorded rule misses them)
                blk_end = pd.Series(ts[te]).groupby(data["groups"][te]).transform("max").to_numpy()
                r["max test-target reach past block end (h)"] = round(float(hours(blk_end, data["info_end"][te]).max()), 1)
                rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(T / "p5_purge_check.csv", index=False)
    cols = ["train rows with any overlap"] + [f"{a} x {b}" for a, b in PAIRS]
    by_s = df.groupby("sector").agg(**{"folds (5 seeds x 5)": ("fold", "size"),
                                       "folds with any overlap": ("train rows with any overlap", lambda x: int((x > 0).sum())),
                                       "recorded rule: overlaps": ("recorded rule: overlapping train rows", "sum"),
                                       **{f"{c} (mean rows per fold)": (c, "mean") for c in cols},
                                       "% of train rows (mean)": ("% of train rows", "mean"),
                                       "max test-target reach past block end (h)": ("max test-target reach past block end (h)", "max")})
    by_s = by_s.round(1).reset_index()
    by_s.to_csv(T / "p5_purge_check_by_sector.csv", index=False)
    (T / "p5_purge_check.md").write_text(
        "# Purge check (Phase 5), generated by `src/evaluation/purge_check.py`\n\n"
        "Recorded L1 outer folds, ET-level-F1 inputs (F1), all 5 seeds. Windows in clock time; input window = "
        "[min(row r-23, t-26 h), t], target window = rows r ... r+143. Counts are training rows.\n\n"
        "## Per sector\n\n" + df_to_markdown(by_s) + "\n\n## Per sector, seed and fold\n\n" + df_to_markdown(df) + "\n",
        encoding="utf-8")
    print(by_s.to_string())


if __name__ == "__main__":
    main()
