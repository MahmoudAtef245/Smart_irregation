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
    python -m src.evaluation.water_effect --config configs/phase2.yaml --stage lags      (Stage C, D-23)
"""
from __future__ import annotations

import argparse
import json
from typing import Any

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


# --------------------------------------------------------------------------------------------- Stage C (D-23)
def _baseline(m: pd.Series, start: pd.Timestamp, hours: float, step: int, min_n: int) -> float | None:
    pre = m.loc[start - pd.Timedelta(hours=hours):start - pd.Timedelta(minutes=step)].dropna()
    return float(pre.median()) if len(pre) >= min_n else None


def _window(m: pd.Series, r: Any, lo: float, hi: float) -> pd.Series:
    """Readings in [end + lo, end + hi) that come before the next episode starts."""
    w_lo, w_hi = r.end + pd.Timedelta(hours=lo), r.end + pd.Timedelta(hours=hi)
    if pd.notna(r.next_start):
        w_hi = min(w_hi, r.next_start)
    w = m.loc[w_lo:w_hi].dropna()
    return w[(w.index >= w_lo) & (w.index < w_hi)]


def lag_effects(m: pd.Series, ep: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Per episode: per-litre rise vs the pre-episode level in each lag window and 1-h bin (D-23)."""
    wl, step = cfg["water_lags"], cfg["sampling_minutes"]
    out = []
    for r in ep.itertuples():
        if r.litres <= 0:
            continue
        base = _baseline(m, r.start, wl["baseline_hours"], step, wl["min_baseline_readings"])
        if base is None:
            continue
        rec = {"start": r.start, "end": r.end, "litres": r.litres}
        for name, (lo, hi) in wl["windows"].items():
            w = _window(m, r, lo, hi)
            rec[name] = float(np.median(w.to_numpy(float) - base)) / r.litres \
                if len(w) >= wl["min_window_readings"] else np.nan
        for h in range(wl["curve_hours"]):
            w = _window(m, r, h, h + 1)
            rec[f"bin_{h:02d}"] = float(np.median(w.to_numpy(float) - base)) / r.litres if len(w) else np.nan
        out.append(rec)
    return pd.DataFrame(out)


def fit_decay(x: np.ndarray, y: np.ndarray, bounds: list[float]) -> tuple[float, float]:
    """Least-squares r0 * exp(-x / T) with r0 >= 0 and T in bounds; returns (r0, T)."""
    from scipy.optimize import curve_fit
    p0 = (max(float(y[0]), 1e-3), float(np.clip(6.0, *bounds)))
    try:
        (r0, T), _ = curve_fit(lambda xx, a, tt: a * np.exp(-xx / tt), x, y, p0=p0,
                               bounds=([0.0, bounds[0]], [np.inf, bounds[1]]), maxfev=20000)
    except (RuntimeError, ValueError):
        return 0.0, np.nan
    return float(r0), float(T)


def binned_curve(eff: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Median per-litre rise per 1-h bin over episodes; bins with too few episodes are dropped."""
    wl = cfg["water_lags"]
    rows = []
    for h in range(wl["curve_hours"]):
        v = eff[f"bin_{h:02d}"].dropna().to_numpy(float) if len(eff) else np.array([])
        if len(v) >= wl["curve_min_episodes"]:
            rows.append({"bin": h, "x_h": h + 0.5, "median_per_litre": float(np.median(v)),
                         "q25": float(np.quantile(v, 0.25)), "q75": float(np.quantile(v, 0.75)), "n_episodes": len(v)})
    return pd.DataFrame(rows, columns=["bin", "x_h", "median_per_litre", "q25", "q75", "n_episodes"])


def lags(cfg: dict) -> None:
    """Lag-window effects (train, train + val) and the training-period response curve + fit (D-23)."""
    we, wl = cfg["water_effect"], cfg["water_lags"]
    events = load_events(cfg)
    ends = period_ends(cfg)
    step = cfg["sampling_minutes"]
    r20 = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_effect.csv").set_index(["sector", "period"])
    rows, curves, train_eff = [], [], {}
    for s in cfg["sectors"]:
        m = cleaned_moisture(cfg, s)
        ep = episodes(events, s, litres_grid(cfg, s), we["merge_gap_hours"], step)
        eff = lag_effects(m, ep, cfg)
        for period in ("train", "trainval"):
            for name, (lo, hi) in wl["windows"].items():
                inside = eff["end"] + pd.Timedelta(hours=hi) < ends[s][period]
                x = eff.loc[inside, name].dropna().to_numpy(float)
                lo_ci, hi_ci = bootstrap_ci(x, we["n_boot"], cfg["seed"])
                rows.append({"sector": s, "period": period, "window": name, "episodes_used": len(x),
                             "median_effect_per_litre": float(np.median(x)) if len(x) else np.nan,
                             "ci95_lo": lo_ci, "ci95_hi": hi_ci,
                             "significant_gt0": bool(len(x) >= 2 and lo_ci > 0)})
        tr = eff[eff["end"] + pd.Timedelta(hours=wl["curve_hours"]) < ends[s]["train"]]
        train_eff[s] = tr
        curves.append(binned_curve(tr, cfg).assign(sector=str(s)))
    curves.append(binned_curve(pd.concat(train_eff.values(), ignore_index=True), cfg).assign(sector="pooled"))
    curve = pd.concat(curves, ignore_index=True)

    fits = {}
    for key, c in curve.groupby("sector"):
        r0, T = fit_decay(c["x_h"].to_numpy(float), c["median_per_litre"].to_numpy(float), wl["tau_bounds_hours"]) \
            if len(c) >= 2 else (0.0, np.nan)
        fits[key] = (r0, T)
    own_ok = [fits[str(s)][1] for s in cfg["sectors"] if fits.get(str(s), (0, np.nan))[0] > 0]
    fit_rows = []
    for s in cfg["sectors"]:
        detect = bool(r20.loc[(s, "train"), "ci95_lo"] > 0)
        r0, T = fits.get(str(s), (0.0, np.nan))
        if detect and r0 > 0:
            used, src = T, "own fit"
        elif fits["pooled"][0] > 0:
            used, src = fits["pooled"][1], "pooled fit (no detectable own effect)" if not detect else "pooled fit (own fit r0 = 0)"
        else:
            used, src = float(np.median(own_ok)), "median of sector fits"
        fit_rows.append({"sector": s, "own_r0_per_litre": r0, "own_T_hours": T, "r20_train_ci_excludes_0": detect,
                         "T_used_hours": used, "shape_source": src,
                         "bins_used": int((curve["sector"] == str(s)).sum())})
    fit_rows.append({"sector": "pooled", "own_r0_per_litre": fits["pooled"][0], "own_T_hours": fits["pooled"][1],
                     "bins_used": int((curve["sector"] == "pooled").sum())})
    fit_t = pd.DataFrame(fit_rows)
    res = pd.DataFrame(rows)
    P = cfg["paths"]
    res.to_csv(P["tables_dir"] / "phase2_water_lags.csv", index=False)
    curve.to_csv(P["tables_dir"] / "phase2_response_curve.csv", index=False)
    fit_t.to_csv(P["tables_dir"] / "phase2_response_fit.csv", index=False)
    md = ["# Stage C: measured water response by lag (definitions: DECISIONS D-23, A-23, A-25)\n",
          "Effect = median over readings in the lag window (after the episode end, before the next episode) of "
          "reading − pre-episode level (median of the 3 h before the start), divided by the litres; median over "
          "episodes, percentile-bootstrap 95 % CI. `significant_gt0` = CI lower bound > 0 (A-25).\n",
          "## Lag windows\n", df_to_markdown(res.round(5)),
          "\n## Response curve fit r(x) = r0 · exp(−x / T), training period (hybrid v2 shape)\n",
          df_to_markdown(fit_t.round(4)), ""]
    (P["tables_dir"] / "phase2_water_lags.md").write_text("\n".join(md), encoding="utf-8")
    response_figure(cfg, curve, fit_t)
    print(res.round(4).to_string())
    print(fit_t.round(4).to_string())


def response_figure(cfg: dict, curve: pd.DataFrame, fit_t: pd.DataFrame) -> None:
    """Binned per-litre response (median, IQR) per sector with the fitted decay and the shape used."""
    from src.viz import style
    import matplotlib.pyplot as plt
    style.apply_style()
    keys = [str(s) for s in cfg["sectors"]] + ["pooled"]
    fig, axes = plt.subplots(1, len(keys), figsize=(17, 3.4))
    ft = fit_t.set_index(fit_t["sector"].astype(str))
    xx = np.linspace(0, cfg["water_lags"]["curve_hours"], 200)
    for ax, k in zip(axes, keys):
        c = curve[curve["sector"] == k]
        col = style.SECTOR_COLORS[int(k)] if k != "pooled" else style.INK
        if len(c):
            ax.fill_between(c["x_h"], c["q25"], c["q75"], color=col, alpha=0.18, lw=0)
            ax.plot(c["x_h"], c["median_per_litre"], "o", color=col, ms=3.5, label="bin median (IQR band)")
        r0, T = ft.loc[k, "own_r0_per_litre"], ft.loc[k, "own_T_hours"]
        if r0 > 0:
            ax.plot(xx, r0 * np.exp(-xx / T), color=col, lw=2, label=f"fit: r0={r0:.3f}, T={T:.1f} h")
        ax.axhline(0, color=style.AXIS, lw=0.8)
        title = "Pooled (all sectors)" if k == "pooled" else f"Sector {k}"
        sub = "" if k == "pooled" else f"\nshape used: T = {ft.loc[k, 'T_used_hours']:.1f} h ({ft.loc[k, 'shape_source'].split(' (')[0]})"
        ax.set_title(title + sub, loc="left", fontsize=8.5)
        ax.set_xlabel("Hours after episode end (h)")
        ax.legend(fontsize=6.5, frameon=False, loc="upper right")
    axes[0].set_ylabel("Moisture rise per litre\n(% VWC per L)")
    fig.suptitle("Measured soil-moisture response to one litre vs hours since irrigation, training-period episodes "
                 "(D-23)", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / "phase2_response_curve", dpi=cfg["figure_dpi"], pdf=True)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    ap.add_argument("--stage", choices=["explore", "estimate", "lags"], required=True)
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    if args.stage == "explore":
        explore(cfg)
    elif args.stage == "estimate":
        estimate(cfg)
    else:
        lags(cfg)


if __name__ == "__main__":
    main()
