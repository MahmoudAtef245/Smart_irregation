"""R-20: the effect of irrigation on soil moisture, estimated from the data itself, per sector.

Stage ``explore`` draws event-aligned moisture curves for the training period. The time windows
of the estimate are chosen from this figure and written to DECISIONS.md (D-16) before stage
``estimate`` computes any number.

Stage ``estimate`` (definition in D-16 and configs/phase2.yaml ``water_effect``):
    episode  = validated events of one sector merged when the next start is < merge_gap after an end
    volume   = litres applied in the episode's bins (grid irrigation minutes x sector flow rate)
    trend    = least-squares line through the cleaned readings in [start - pre_h, start)
    rise     = median of (reading - trend extrapolated to the reading's time) over the readings
               in [end + post_from_h, end + post_to_h]
    effect   = rise / volume   (% VWC per litre)
Episodes are skipped when the pre or post window has too few readings, or when another episode
starts before the post window ends. Results: median effect, a bootstrap 95 % CI over episodes
and the number of episodes, per sector, on the training period (used by the hybrid, R-21) and on
train + validation (used for the Stage-B water-response column).

Usage:
    python -m src.evaluation.water_effect --config configs/phase2.yaml --stage explore
    python -m src.evaluation.water_effect --config configs/phase2.yaml --stage estimate
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.data.load import load_events, load_merged
from src.utils import load_config, set_seeds


def cleaned_moisture(cfg: dict, sector: int) -> pd.Series:
    """Cleaned moisture (fault-flagged readings removed) on the sector's 10-min grid."""
    f = pd.read_csv(cfg["paths"]["interim_dir"] / f"trackM_flags_sector{sector}.csv", parse_dates=["ts"])
    v = f.set_index("ts")["value"]
    g = load_merged(cfg, sector)
    return v.reindex(g.index)


def litres_grid(cfg: dict, sector: int) -> pd.Series:
    """Litres applied per 10-min bin (Track M flow rates, R-10)."""
    g = load_merged(cfg, sector)
    return g["irrigation_duration_minutes"].fillna(0.0) * cfg["flow_rate"][sector]


def episodes(events: pd.DataFrame, sector: int, litres: pd.Series, merge_gap_h: float, step_min: int) -> pd.DataFrame:
    """Merge a sector's events into episodes and attach the litres applied in their bins."""
    e = events[events["sector"] == sector].sort_values("start")
    rows: list[dict] = []
    for r in e.itertuples():
        if rows and (r.start - rows[-1]["end"]) < pd.Timedelta(hours=merge_gap_h):
            rows[-1]["end"] = max(rows[-1]["end"], r.end)
            rows[-1]["n_events"] += 1
        else:
            rows.append({"start": r.start, "end": r.end, "n_events": 1})
    ep = pd.DataFrame(rows)
    step = f"{step_min}min"
    ep["litres"] = [float(litres.loc[s.floor(step):en.floor(step)].sum()) for s, en in zip(ep["start"], ep["end"])]
    ep["next_start"] = ep["start"].shift(-1)
    ep["prev_end"] = ep["end"].shift(1)
    return ep


def period_ends(cfg: dict) -> dict[int, dict[str, pd.Timestamp]]:
    """End of the training period (cut1 - gap) and of the validation period (cut2 - gap) per sector."""
    meta = json.loads((cfg["paths"]["splits_dir"] / "trackM_split.json").read_text(encoding="utf-8"))
    gap = pd.Timedelta(hours=cfg["split"]["gap_hours"])
    return {int(s): {"train": pd.Timestamp(m["cut1"]) - gap, "trainval": pd.Timestamp(m["cut2"]) - gap}
            for s, m in meta.items()}


def explore(cfg: dict) -> None:
    """Event-aligned moisture curves (training period, isolated episodes) to choose the windows."""
    from src.viz import style
    import matplotlib.pyplot as plt
    style.apply_style()
    we = cfg["water_effect"]
    events = load_events(cfg)
    ends = period_ends(cfg)
    lo, hi = we["explore_window_hours"]
    step = cfg["sampling_minutes"]
    fig, axes = plt.subplots(1, len(cfg["sectors"]), figsize=(15, 3.4), sharey=False)
    rows = []
    for ax, s in zip(axes, cfg["sectors"]):
        m = cleaned_moisture(cfg, s)
        ep = episodes(events, s, litres_grid(cfg, s), we["merge_gap_hours"], step)
        iso = pd.Timedelta(hours=we["explore_isolation_hours"])
        ep = ep[(ep["end"] + pd.Timedelta(hours=hi) < ends[s]["train"])
                & ((ep["prev_end"].isna()) | (ep["start"] - ep["prev_end"] > iso))]
        pts = []          # (hours after end, moisture - pre median, episode id)
        n_ep = 0
        for k, r in enumerate(ep.itertuples()):
            pre = m.loc[r.start - pd.Timedelta(hours=3):r.start - pd.Timedelta(minutes=step)].dropna()
            if len(pre) < 2:
                continue
            stop = r.end + pd.Timedelta(hours=hi)
            if pd.notna(r.next_start):
                stop = min(stop, r.next_start)
            w = m.loc[r.end + pd.Timedelta(hours=lo):stop].dropna()
            w = w[(w.index < r.start) | (w.index >= r.end)]     # readings during irrigation left out
            if w.empty:
                continue
            n_ep += 1
            hrs_ = (w.index - r.end).total_seconds() / 3600
            pts += [(h, v - float(pre.median()), k) for h, v in zip(hrs_, w.to_numpy(float))]
        d = pd.DataFrame(pts, columns=["h", "rise", "ep"])
        d["hbin"] = np.floor(d["h"]).astype(int) if len(d) else []
        # median per episode within each 1-h bin, then median and IQR across episodes
        g = d.groupby(["hbin", "ep"])["rise"].median().groupby("hbin")
        med, q1, q3, cnt = g.median(), g.quantile(0.25), g.quantile(0.75), g.size()
        ok = cnt[cnt >= 3].index
        col = style.SECTOR_COLORS[s]
        x = np.asarray(ok, dtype=float) + 0.5
        ax.fill_between(x, q1[ok], q3[ok], color=col, alpha=0.2, lw=0)
        ax.plot(x, med[ok], color=col, lw=2, marker="o", ms=3)
        ax.axvline(0, color=style.INK_2, lw=0.8, ls="--")
        ax.axhline(0, color=style.AXIS, lw=0.8)
        ax.set_title(f"Sector {s}: {n_ep} isolated episodes", loc="left", fontsize=9)
        ax.set_xlabel("Hours after episode end")
        for hb in med.index:
            rows.append({"sector": s, "hours_after_end_bin": int(hb), "median_rise": round(float(med[hb]), 2),
                         "q25": round(float(q1[hb]), 2), "q75": round(float(q3[hb]), 2),
                         "n_episodes": int(cnt[hb])})
    axes[0].set_ylabel("Moisture minus pre-episode\nmedian (% VWC)")
    fig.suptitle("Event-aligned soil-moisture response, training period (median and interquartile range)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / "phase2_event_response_explore", dpi=cfg["figure_dpi"], pdf=True)
    t = pd.DataFrame(rows)
    t.to_csv(cfg["paths"]["tables_dir"] / "phase2_event_response_explore.csv", index=False)
    print(t.pivot(index="hours_after_end_bin", columns="sector", values="median_rise").to_string())
    print(t.pivot(index="hours_after_end_bin", columns="sector", values="n_episodes").to_string())


def effect_per_episode(m: pd.Series, ep: pd.DataFrame, we: dict, step: int) -> pd.DataFrame:
    """Apply the D-16 definition to every episode; returns one row per episode with reason if skipped."""
    out = []
    for r in ep.itertuples():
        rec = {"start": r.start, "end": r.end, "n_events": r.n_events, "litres": r.litres, "used": False}
        pre = m.loc[r.start - pd.Timedelta(hours=we["pre_hours"]):r.start - pd.Timedelta(minutes=step)].dropna()
        post_lo = r.end + pd.Timedelta(hours=we["post_from_hours"])
        post_hi = r.end + pd.Timedelta(hours=we["post_to_hours"])
        post = m.loc[post_lo:post_hi].dropna()
        if r.litres <= 0:
            rec["skip"] = "no litres on the grid"
        elif len(pre) < we["min_pre_readings"]:
            rec["skip"] = "too few pre readings"
        elif len(post) < we["min_post_readings"]:
            rec["skip"] = "too few post readings"
        elif pd.notna(r.next_start) and r.next_start <= post_hi:
            rec["skip"] = "next episode inside post window"
        else:
            x = (pre.index - r.start).total_seconds() / 3600
            b, a = np.polyfit(x, pre.to_numpy(float), 1) if len(pre) >= 2 else (0.0, float(pre.iloc[0]))
            xp = (post.index - r.start).total_seconds() / 3600
            rise = float(np.median(post.to_numpy(float) - (a + b * xp)))
            rec |= {"pre_slope_per_h": float(b), "rise": rise, "effect_per_litre": rise / r.litres, "used": True,
                    "skip": ""}
        out.append(rec)
    return pd.DataFrame(out)


def bootstrap_ci(x: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    """Percentile bootstrap 95 % CI of the median."""
    if len(x) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(x, size=(n_boot, len(x)), replace=True), axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def estimate(cfg: dict) -> pd.DataFrame:
    """Median effect per litre, bootstrap CI and n per sector, for the training and train+val periods."""
    we = cfg["water_effect"]
    events = load_events(cfg)
    ends = period_ends(cfg)
    step = cfg["sampling_minutes"]
    rows, per_ep = [], []
    for s in cfg["sectors"]:
        m = cleaned_moisture(cfg, s)
        ep = episodes(events, s, litres_grid(cfg, s), we["merge_gap_hours"], step)
        eff = effect_per_episode(m, ep, we, step)
        eff["sector"] = s
        for period in ("train", "trainval"):
            # the whole post window must lie inside the period
            inside = eff["end"] + pd.Timedelta(hours=we["post_to_hours"]) < ends[s][period]
            d = eff[inside & eff["used"]]
            x = d["effect_per_litre"].to_numpy(float)
            lo, hi = bootstrap_ci(x, we["n_boot"], cfg["seed"])
            rows.append({"sector": s, "period": period, "episodes_in_period": int(inside.sum()),
                         "episodes_used": len(x),
                         "median_effect_per_litre": float(np.median(x)) if len(x) else np.nan,
                         "ci95_lo": lo, "ci95_hi": hi,
                         "median_rise": float(d["rise"].median()) if len(x) else np.nan,
                         "median_litres": float(d["litres"].median()) if len(x) else np.nan,
                         "share_positive": float((x > 0).mean()) if len(x) else np.nan})
            per_ep.append(eff[inside].assign(period=period))
    res = pd.DataFrame(rows)
    P = cfg["paths"]
    res.to_csv(P["tables_dir"] / "phase2_water_effect.csv", index=False)
    pd.concat(per_ep).to_csv(P["interim_dir"] / "phase2_water_effect_episodes.csv", index=False)
    skips = pd.concat(per_ep)
    skips = skips[skips["period"] == "trainval"].groupby(["sector", "skip"]).size().unstack(fill_value=0)
    md = ["# R-20 water effect estimated from irrigation episodes (definition: DECISIONS D-16)\n",
          "Effect = rise of moisture after the episode relative to the pre-episode trend, per litre applied "
          "(% VWC per L). Median over episodes, percentile-bootstrap 95 % CI of the median.\n",
          df_to_markdown(res.round(5)), "\n## Episodes skipped (train + validation period)\n",
          df_to_markdown(skips.reset_index()), ""]
    (P["tables_dir"] / "phase2_water_effect.md").write_text("\n".join(md), encoding="utf-8")
    print(res.round(5).to_string())
    print(skips.to_string())
    return res


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    ap.add_argument("--stage", choices=["explore", "estimate"], required=True)
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    if args.stage == "explore":
        explore(cfg)
    else:
        estimate(cfg)


if __name__ == "__main__":
    main()
