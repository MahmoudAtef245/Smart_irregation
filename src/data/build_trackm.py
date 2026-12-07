"""Build the Track M dataset (R-02, R-04, R-05, R-06, R-10).

Two candidate moisture sources are cleaned with the same rule and compared on the number
of valid 24-h pairs:
    merged     : 02_processed_data/merged soil_moisture (raw 10-min bin means)
    published  : 02_processed_data/preprocessed soil_moisture, keeping only bins that hold a
                 real reading in the merged layer (the authors' interpolated values are dropped)
The source with more valid pairs over all sectors is used for every sector.

Outputs
    data/processed/trackM_sector{s}.csv            model-ready rows (t with valid input + target)
    data/interim/trackM_flags_sector{s}.csv        every reading with its cleaning flag
    reports/tables/phase1_trackM_rowcounts.{csv,md}
    reports/tables/phase1_fault_counts.csv, phase1_fault_floor_justification.csv
    reports/tables/phase1_ec_check.csv, phase1_trackM_inputs.md
    reports/figures/phase1_fault_rule.png

Usage:
    python -m src.data.build_trackm --config configs/phase1.yaml
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.data.faults import FLAGS, clean_moisture, floor_justification
from src.data.load import load_events, load_merged, load_published, season_end
from src.features.trackm import build_features
from src.utils import load_config, set_seeds


def published_observed(cfg: dict, sector: int, grid: pd.DataFrame) -> pd.Series:
    """Published cleaned moisture, restricted to bins with a real merged reading."""
    p = load_published(cfg, sector).set_index("ts")["soil_moisture"]
    real = grid["soil_moisture"].reindex(p.index).notna()
    return p[real].reindex(grid.index)


def count_pairs(feat: pd.DataFrame) -> int:
    ok = feat["soil_moisture"].notna() & feat["target_24h"].notna() & feat["water_vol_to_24h"].notna()
    return int(ok.sum())


def ec_check(cfg: dict) -> pd.DataFrame:
    """Is the dataset's EC bulk EC from the moisture probe? Evidence from ids, timing and correlation."""
    raw_dir = cfg["paths"]["raw_sensor_dir"]
    sut = pd.read_csv(raw_dir / "MEASUREMENT_sut.csv", parse_dates=["measurement_date"])
    ce = pd.read_csv(raw_dir / "MEASUREMENT_ce.csv", parse_dates=["measurement_date"])
    recs = []
    for s in cfg["sectors"]:
        a = sut[sut["fk_iot_node"] == f"SUT0000{s}"].sort_values("measurement_date")
        b = ce[ce["fk_iot_node"] == f"SNPK0000{s}_CE"].sort_values("measurement_date")
        m = pd.merge_asof(a[["measurement_date"]], b[["measurement_date"]].rename(columns={"measurement_date": "ce_ts"}),
                          left_on="measurement_date", right_on="ce_ts", direction="nearest")
        dt = (m["measurement_date"] - m["ce_ts"]).abs().dt.total_seconds()
        g = load_merged(cfg, s)
        lo, hi = cfg["valid_ec"]
        pair = g[["soil_moisture", "ec"]].dropna()
        pair = pair[pair["ec"].between(lo, hi) & pair["soil_moisture"].between(0.01, 100)]
        recs.append({
            "sector": s, "moisture_node": f"SUT0000{s}", "ec_node": f"SNPK0000{s}_CE",
            "moisture_readings": len(a), "ec_readings": len(b),
            "pct_moisture_readings_with_ec_within_1s": round(100 * float((dt <= 1).mean()), 1),
            "pct_within_60s": round(100 * float((dt <= 60).mean()), 1),
            "pearson_ec_vs_moisture_same_bin": round(float(pair["ec"].corr(pair["soil_moisture"])), 3),
            "spearman_ec_vs_moisture_same_bin": round(float(pair["ec"].corr(pair["soil_moisture"], method="spearman")), 3),
            "n_bins": len(pair),
        })
    return pd.DataFrame(recs)


INPUT_TABLE = [
    ("soil_moisture", "cleaned probe reading in bin t", "tau = t + 10 min", "AquaGuard: yes (root-zone weighted 10/30/60 cm, A-16)"),
    ("ec", "probe EC in bin t; error codes -> missing (R-05)", "tau", "no (F2+EC only)"),
    ("ph", "probe pH in bin t; error codes -> missing (R-05)", "tau", "no"),
    ("weather_temp/humidity/rain/radiation", "ERA5 value of bin t - 60 min", "hour <= t", "yes (node sensors)"),
    ("weather_pressure, weather_wind_speed", "ERA5 value of bin t - 60 min", "hour <= t", "forecast only (OpenWeatherMap, 3-h steps)"),
    ("soil_temperature_0-7cm", "ERA5 value of bin t - 60 min", "hour <= t", "no (node probe is at 30 cm)"),
    ("soil_temperature_7-18cm", "ERA5 7-28 cm band, bin t - 60 min", "hour <= t", "yes (stands in for the 30-cm probe)"),
    ("quarter, day_period", "calendar of t", "tau", "yes (clock)"),
    ("water_vol_past_4h", "litres in bins t-23 ... t (sector flow rate, S5 = 0.4 L/min)", "tau", "yes (controller)"),
    ("water_vol_to_24h", "PLANNED litres in bins t+1 ... t+144 = (tau, tau + 24 h] (decision variable, R-09)", "decision at tau", "yes (controller / optimiser)"),
    ("target_24h (not an input)", "cleaned reading in bin t+144, else t+143, else t+145", "tau + 24 h (+/- 10 min)", "-"),
]


def fault_figure(cfg: dict, flags: dict[int, pd.DataFrame], counts: pd.DataFrame) -> None:
    from src.viz import style
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    style.apply_style()
    colors = {"out_of_range": style.CATEGORICAL[1], "zero_or_below": style.CATEGORICAL[7],
              "below_floor": style.CATEGORICAL[6], "isolated_drop": style.CATEGORICAL[3],
              "spike": style.CATEGORICAL[4], "flatline_tail": style.CATEGORICAL[2]}
    S = cfg["sectors"]
    fig, axes = plt.subplots(len(S), 1, figsize=(11, 2.3 * len(S)), sharex=True)
    for ax, s in zip(axes, S):
        f = flags[s]
        ok = f[f["flag"] == "ok"]
        ax.scatter(ok.index, ok["value"], s=1, color="#9c9c9c", label="kept", rasterized=True)
        for fl, col in colors.items():
            d = f[f["flag"] == fl]
            if len(d):
                ax.scatter(d.index, d["raw"].clip(-10, 120), s=5, color=col, label=fl.replace("_", " "), rasterized=True)
        ax.axhline(cfg["fault_rule"]["floor"], color=style.INK_2, lw=0.8, ls="--")
        c = counts[counts["sector"] == s].iloc[0]
        txt = ", ".join(f"{k.replace('_', ' ')} {int(c[k])}" for k in FLAGS[1:] if c[k] > 0)
        ax.set_title(f"Sector {s}: flagged {int(c['flagged'])} of {int(c['readings'])} readings ({txt})", loc="left", fontsize=9)
        ax.set_ylim(-12, 122)
        ax.set_ylabel("Soil moisture\n(% VWC)")
    h, l = [], []
    for ax in axes:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh)
                l.append(ll)
    fig.legend(h, l, loc="upper center", ncol=7, markerscale=3, bbox_to_anchor=(0.5, 1.0))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    axes[-1].set_xlabel("Date (2025, local time); dashed line = floor 5 % VWC; values clipped to [-10, 120] for display")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    style.save(fig, cfg["paths"]["figures_dir"] / "phase1_fault_rule", dpi=cfg["figure_dpi"], pdf=True)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase1.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    P = cfg["paths"]
    for k in ("processed_dir", "interim_dir", "tables_dir", "figures_dir"):
        P[k].mkdir(parents=True, exist_ok=True)
    events = load_events(cfg)

    grids, raw_by_sector, results = {}, {}, {}
    for s in cfg["sectors"]:
        g = load_merged(cfg, s)
        grids[s] = g
        raw_by_sector[s] = g["soil_moisture"]
        for src in ("merged", "published"):
            series = g["soil_moisture"] if src == "merged" else published_observed(cfg, s, g)
            fl = clean_moisture(series, cfg)
            moist = fl["value"].reindex(g.index)
            feat = build_features(g, moist, s, cfg)
            results[(s, src)] = (fl, feat)

    pairs = {src: sum(count_pairs(results[(s, src)][1]) for s in cfg["sectors"]) for src in ("merged", "published")}
    chosen = max(pairs, key=pairs.get)
    print(f"valid 24-h pairs: {pairs} -> using '{chosen}'")

    rowcounts, fcounts, flags_chosen = [], [], {}
    for s in cfg["sectors"]:
        g = grids[s]
        send = season_end(cfg, events, s)
        for src in ("merged", "published"):
            fl, feat = results[(s, src)]
            n_obs = len(fl)
            rec = {"sector": s, "source": src, "chosen": src == chosen, "grid_bins": len(g), "readings": n_obs}
            remaining = n_obs
            for flag in FLAGS[1:]:
                remaining -= int((fl["flag"] == flag).sum())
                rec[f"after_{flag}"] = remaining
            has_t = feat["target_24h"].notna() & feat["soil_moisture"].notna()
            rec["with_target_at_24h"] = int(has_t.sum())
            rec["of_which_exact_24h"] = int((has_t & ((feat["target_ts"] - feat.index.to_series()) == pd.Timedelta(hours=24))).sum())
            final = has_t & feat["water_vol_to_24h"].notna() & feat["water_vol_past_4h"].notna()
            rec["final_rows"] = int(final.sum())
            rec["in_season_rows"] = int((final & (feat.index <= send)).sum())
            rec["dry_down_rows"] = int((final & (feat.index > send)).sum())
            rec["season_end"] = send
            rowcounts.append(rec)
            if src == chosen:
                flags_chosen[s] = fl
                c = fl["flag"].value_counts()
                fcounts.append({"sector": s, "readings": n_obs, "flagged": int((fl["flag"] != "ok").sum()),
                                **{k: int(c.get(k, 0)) for k in FLAGS}})
                fl.to_csv(P["interim_dir"] / f"trackM_flags_sector{s}.csv", index_label="ts")
                out = feat[final].copy()
                out["in_season"] = out.index <= send
                out.to_csv(P["processed_dir"] / f"trackM_sector{s}.csv", index_label="ts")

    rc = pd.DataFrame(rowcounts)
    rc.to_csv(P["tables_dir"] / "phase1_trackM_rowcounts.csv", index=False)
    (P["tables_dir"] / "phase1_trackM_rowcounts.md").write_text(
        "# Track M row counts after each processing step\n\n"
        f"Valid 24-h pairs over all sectors: {pairs}. Chosen source: **{chosen}**.\n\n"
        "`after_<flag>` = readings left after removing that flag (steps in order, src/data/faults.py). "
        "`with_target_at_24h` = kept readings whose bin t+24 h (or +/- 10 min) also holds a kept reading.\n\n"
        + df_to_markdown(rc) + "\n", encoding="utf-8")
    fc = pd.DataFrame(fcounts)
    fc.to_csv(P["tables_dir"] / "phase1_fault_counts.csv", index=False)
    fj = floor_justification(raw_by_sector, cfg)
    fj.to_csv(P["tables_dir"] / "phase1_fault_floor_justification.csv", index=False)
    ec = ec_check(cfg)
    ec.to_csv(P["tables_dir"] / "phase1_ec_check.csv", index=False)
    inp = pd.DataFrame(INPUT_TABLE, columns=["input", "construction", "available at", "AquaGuard node"])
    (P["tables_dir"] / "phase1_trackM_inputs.md").write_text(
        "# Track M inputs and when each becomes available\n\n"
        "Bin t = [t, t + 10 min); decision time tau = t + 10 min. Only `water_vol_to_24h` (the decision) "
        "refers to time after tau (R-09).\n\n" + df_to_markdown(inp) + "\n", encoding="utf-8")
    fault_figure(cfg, flags_chosen, fc)
    print(rc.to_string())
    print(fc.to_string())
    print(fj.to_string())
    print(ec.to_string())
    (P["tables_dir"] / "phase1_trackM_build_summary.json").write_text(
        json.dumps({"pairs": pairs, "chosen": chosen}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
