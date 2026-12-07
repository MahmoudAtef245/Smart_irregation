"""Splits: Track M option C (R-03), grouped CV folds for the ladder, purging.

Option C, per sector, on Track M rows:
    season rows  = t <= season_end (last validated event end + 24 h)
    cut1, cut2   = timestamps at cumulative quantiles (r1, r2) of the season rows
    train        = t < cut1 - gap and target_ts < cut1
    val          = cut1 <= t < cut2 - gap and target_ts < cut2
    test         = cut2 <= t <= season_end          (in-season test)
    test_dry     = t > season_end                   (out-of-season test, never used for selection)
    gap          = everything else in the season (dropped)
Ratios are tried in order until validation and test each see >= min_events validated events
(an event is "seen" by a split when its start lies in (t, t + 24 h] for some row t of the split).
If no ratio works the script stops (R-03: never drop a sector).

Usage:
    python -m src.data.split --config configs/phase1.yaml
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.data.load import load_events, season_end
from src.utils import load_config, set_seeds

SPLITS = ["train", "val", "test", "test_dry"]


def load_trackm(cfg: dict, sector: int) -> pd.DataFrame:
    """Model-ready Track M rows of one sector."""
    p = cfg["paths"]["processed_dir"] / f"trackM_sector{sector}.csv"
    return pd.read_csv(p, parse_dates=["ts", "target_ts"])


def assign_option_c(ts: pd.Series, target_ts: pd.Series, send: pd.Timestamp,
                    r1: float, r2: float, gap: pd.Timedelta) -> tuple[pd.Series, pd.Timestamp, pd.Timestamp]:
    """Label each row train / val / test / test_dry / gap for one sector."""
    season = ts <= send
    st = ts[season].sort_values().reset_index(drop=True)
    cut1 = st.iloc[int(r1 * len(st))]
    cut2 = st.iloc[int(r2 * len(st))]
    lab = pd.Series("gap", index=ts.index)
    lab[season & (ts < cut1 - gap) & (target_ts < cut1)] = "train"
    lab[season & (ts >= cut1) & (ts < cut2 - gap) & (target_ts < cut2)] = "val"
    lab[season & (ts >= cut2)] = "test"
    lab[~season] = "test_dry"
    return lab, cut1, cut2


def events_seen(ts: pd.Series, starts: pd.Series, horizon: pd.Timedelta) -> int:
    """Number of events whose start lies in (t, t + horizon] for at least one row time t."""
    if len(ts) == 0:
        return 0
    t = np.sort(ts.values)
    n = 0
    for s in starts.values:
        i = np.searchsorted(t, s, side="left") - 1          # last t < s
        if i >= 0 and s - t[i] <= horizon.to_timedelta64():
            n += 1
    return n


def events_in_window(ts: pd.Series, starts: pd.Series) -> int:
    """Events whose start lies between the first and last row time of the split."""
    if len(ts) == 0:
        return 0
    return int(((starts >= ts.min()) & (starts <= ts.max())).sum())


def pooled_exclusion(assign: pd.DataFrame, margin: pd.Timedelta, splits: list[str]) -> pd.Series:
    """True for rows that a pooled model must NOT train on (R-03).

    A row is excluded when its timestamp lies inside [first t - margin, last t + margin] of any
    sector's split in ``splits``.
    """
    excl = pd.Series(False, index=assign.index)
    for (_, sp), d in assign[assign["split"].isin(splits)].groupby(["sector", "split"]):
        lo, hi = d["ts"].min() - margin, d["ts"].max() + margin
        excl |= (assign["ts"] >= lo) & (assign["ts"] <= hi)
    return excl


def block_groups(ts: pd.Series, block_days: int) -> np.ndarray:
    """Consecutive block index counted from the first timestamp (A-06)."""
    return ((ts - ts.min()) // pd.Timedelta(days=block_days)).astype(int).values


def purge_train(train_idx: np.ndarray, test_idx: np.ndarray, groups: np.ndarray,
                ts: np.ndarray, info_start: np.ndarray, info_end: np.ndarray) -> np.ndarray:
    """Drop training rows whose information interval overlaps any test block's time range.

    The information interval of a row spans every time its features or target look at.
    A test block's range is [first, last] timestamp of its test rows.
    """
    keep = np.ones(len(train_idx), dtype=bool)
    s, e = info_start[train_idx], info_end[train_idx]
    for g in np.unique(groups[test_idx]):
        tt = ts[test_idx][groups[test_idx] == g]
        lo, hi = tt.min(), tt.max()
        keep &= ~((s <= hi) & (e >= lo))
    return train_idx[keep]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase1.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    P = cfg["paths"]
    sp = cfg["split"]
    gap = pd.Timedelta(hours=sp["gap_hours"])
    horizon = pd.Timedelta(hours=cfg["horizon_hours"])
    events = load_events(cfg)

    parts, meta, ev_rows = [], {}, []
    failed = []
    for s in cfg["sectors"]:
        d = load_trackm(cfg, s)
        send = season_end(cfg, events, s)
        starts = events.loc[events["sector"] == s, "start"]
        chosen = None
        for r1, r2 in sp["ratios_try"]:
            lab, c1, c2 = assign_option_c(d["ts"], d["target_ts"], send, r1, r2, gap)
            seen = {k: events_seen(d.loc[lab == k, "ts"], starts, horizon) for k in SPLITS}
            for k in SPLITS:
                ev_rows.append({"sector": s, "ratios": f"{r1:.2f}/{r2:.2f}", "split": k,
                                "rows": int((lab == k).sum()),
                                "from": d.loc[lab == k, "ts"].min(), "to": d.loc[lab == k, "ts"].max(),
                                "events_seen_by_rows": seen[k],
                                "events_in_time_window": events_in_window(d.loc[lab == k, "ts"], starts),
                                "rows_with_water_to_gt0": int((d.loc[lab == k, "water_vol_to_24h"] > 0).sum())})
            ok = seen["val"] >= sp["min_events"] and seen["test"] >= sp["min_events"]
            if ok:
                chosen = (r1, r2, lab, c1, c2)
                break
        if chosen is None:
            failed.append(s)
            continue
        r1, r2, lab, c1, c2 = chosen
        meta[s] = {"ratios": [r1, r2], "cut1": str(c1), "cut2": str(c2), "season_end": str(send),
                   "gap_hours": sp["gap_hours"], "default_ratios_used": [r1, r2] == sp["ratios_try"][0]}
        parts.append(pd.DataFrame({"sector": s, "ts": d["ts"], "target_ts": d["target_ts"], "split": lab}))

    evt = pd.DataFrame(ev_rows)
    evt.to_csv(P["tables_dir"] / "phase1_events_per_split_all_attempts.csv", index=False)
    if failed:
        print(f"STOP: sectors {failed} cannot get >= {sp['min_events']} events into both validation and test.")
        print(evt[evt["sector"].isin(failed)].to_string())
        sys.exit(2)

    assign = pd.concat(parts, ignore_index=True)
    margin = pd.Timedelta(hours=sp["pooled_exclusion_margin_hours"])
    assign["pooled_excluded_strict"] = pooled_exclusion(assign, margin, ["val", "test", "test_dry"])
    assign["pooled_excluded_inseason"] = pooled_exclusion(assign, margin, ["val", "test"])
    P["splits_dir"].mkdir(parents=True, exist_ok=True)
    assign.to_csv(P["splits_dir"] / "trackM_split_assignments.csv", index=False)
    (P["splits_dir"] / "trackM_split.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    used = evt[evt.apply(lambda r: r["ratios"] == f"{meta[r['sector']]['ratios'][0]:.2f}/{meta[r['sector']]['ratios'][1]:.2f}", axis=1)]
    used.to_csv(P["tables_dir"] / "phase1_events_per_split.csv", index=False)
    tr = assign[assign["split"] == "train"]
    pex = []
    for s in cfg["sectors"]:
        t = tr[tr["sector"] == s]
        pex.append({"sector": s, "train_rows": len(t),
                    "excluded_strict (val+test+dry windows)": int(t["pooled_excluded_strict"].sum()),
                    "excluded_inseason (val+test windows)": int(t["pooled_excluded_inseason"].sum())})
    pex.append({"sector": "all", "train_rows": len(tr),
                "excluded_strict (val+test+dry windows)": int(tr["pooled_excluded_strict"].sum()),
                "excluded_inseason (val+test windows)": int(tr["pooled_excluded_inseason"].sum())})
    pex = pd.DataFrame(pex)
    pex.to_csv(P["tables_dir"] / "phase1_pooled_exclusion.csv", index=False)
    md = ("# Track M option-C split (R-03)\n\n"
          f"Cuts per sector (data/splits/trackM_split.json):\n\n```json\n{json.dumps(meta, indent=2)}\n```\n\n"
          "## Rows and irrigation events per split\n\n"
          "`events_seen_by_rows` = validated events whose start lies in (t, t + 24 h] for at least one row t of the split "
          "(the requirement, >= 3 in val and test). `events_in_time_window` = events starting between the split's first and last row.\n\n"
          + df_to_markdown(used) + "\n\n## Pooled-model exclusion (rows of each sector's TRAIN split removed)\n\n"
          + df_to_markdown(pex) + "\n")
    (P["tables_dir"] / "phase1_split.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
