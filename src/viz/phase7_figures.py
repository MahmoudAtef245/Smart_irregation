"""Phase 7 step 7.2 figures, drawn only from the written tables (no model is fitted, no number is computed anew
beyond reading the CSVs).

    python -m src.viz.phase7_figures --config configs/phase7.yaml

Figures (PNG 300 dpi + PDF, reports/figures/):
- ``phase7_ablation_table3``: per Table 3 metric and sector, mean ± SD over seeds 42-46 of A-F and of the
  reproduction R, with the published value (Table 3, p. 11) as a black bar.
- ``phase7_ablation_effects``: the six pre-registered effects (``phase7_ablation_decomposition.csv``), per sector
  and as the mean over sectors, signed so that positive = the first configuration is better.
- ``phase7_water_response`` (only if ``phase7_water_boxstats.csv`` exists): median predicted moisture change
  (interquartile range as bars) against added water, per configuration and sector.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils import PROJECT_ROOT, load_config
from src.viz.style import CATEGORICAL, INK, INK_2, SECTOR_COLORS, apply_style, save

TABLE3 = ["F1_macro", "Accuracy", "MAE", "R2"]
LOWER_BETTER = {"MAE"}
UNITS = {"F1_macro": "F1-macro (–)", "Accuracy": "Accuracy (–)", "MAE": "MAE (% VWC)", "R2": "R² (–)"}
CONFIGS = ["A", "B", "C", "D", "E", "F"]
# R in neutral grey; A-F in the fixed categorical order
COLORS = {c: CATEGORICAL[i] for i, c in enumerate(CONFIGS)} | {"R": "#8c8c8c"}


def _mean_sd(s: str) -> tuple[float, float]:
    """Parse a '0.914 ± 0.008' cell."""
    m, sd = s.split("±")
    return float(m), float(sd)


def fig_table3(cfg: dict) -> None:
    """Mean ± SD per configuration, sector and metric, with the published value."""
    td = cfg["paths"]["tables_dir"]
    met = pd.read_csv(td / "phase7_ablation_metrics.csv")
    ref = pd.read_csv(td / "phase7_ablation_A_table3.csv")
    pub_col = [c for c in ref.columns if c.startswith("published")][0]
    rep_col = [c for c in ref.columns if c.startswith("our reproduction")][0]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    order = ["R"] + CONFIGS
    w = 0.8 / len(order)
    for ax, m in zip(axes.flat, TABLE3):
        for s in range(1, 6):
            row = ref[(ref["sector"] == s) & (ref["metric"] == m)].iloc[0]
            for j, c in enumerate(order):
                if c == "R":
                    mu, sd = _mean_sd(row[rep_col])
                else:
                    r = met[(met["config"] == c) & (met["sector"] == s) & (met["metric"] == m)].iloc[0]
                    mu, sd = r["mean"], r["sd"]
                x = s - 0.4 + (j + 0.5) * w
                ax.errorbar(x, mu, yerr=sd, fmt="o", ms=4, color=COLORS[c], capsize=2, lw=1,
                            label=(("R (reproduction)" if c == "R" else c) if s == 1 else None))
            ax.hlines(float(row[pub_col]), s - 0.42, s + 0.42, color=INK, lw=2,
                      label=("published (Table 3, p. 11)" if s == 1 else None))
        ax.set_xticks(range(1, 6), [f"S{s}" for s in range(1, 6)])
        ax.set_xlabel("sector")
        ax.set_ylabel(UNITS[m] + (" — lower is better" if m in LOWER_BETTER else " — higher is better"))
        ax.set_title(m)
    h, lab = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=8, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Step 7.2 ablation: mean ± SD over seeds 42–46 (Track R, L0)", color=INK)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    save(fig, cfg["paths"]["figures_dir"] / "phase7_ablation_table3", dpi=cfg.get("figure_dpi", 300), pdf=True)


def fig_effects(cfg: dict) -> None:
    """The six effects per metric, signed so that positive = first configuration better."""
    dec = pd.read_csv(cfg["paths"]["tables_dir"] / "phase7_ablation_decomposition.csv")
    effects = list(dict.fromkeys(dec["effect"]))
    fig, axes = plt.subplots(1, 4, figsize=(13, 4.2), sharey=True)
    for ax, m in zip(axes, TABLE3):
        sign = -1.0 if m in LOWER_BETTER else 1.0
        for i, e in enumerate(effects):
            d = dec[(dec["effect"] == e) & (dec["metric"] == m)]
            for _, r in d[d["sector"] != "mean over sectors"].iterrows():
                ax.plot(sign * r["mean_diff"], i, "o", ms=4, color=SECTOR_COLORS[int(r["sector"])], alpha=0.9,
                        label=(f"S{int(r['sector'])}" if i == 0 else None))
            mo = d[d["sector"] == "mean over sectors"]["mean_diff"].iloc[0]
            ax.plot(sign * mo, i, "D", ms=7, mfc="none", mec=INK, mew=1.4,
                    label=("mean over sectors" if i == 0 else None))
        ax.axvline(0, color=INK_2, lw=0.8)
        ax.set_title(m)
        ax.set_xlabel(f"improvement in {UNITS[m]}\n(positive = first configuration better)")
    axes[0].set_yticks(range(len(effects)), effects)
    axes[0].invert_yaxis()
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=6, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Step 7.2: paired effects (mean of the seed-paired differences, seeds 42–46)", color=INK)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    save(fig, cfg["paths"]["figures_dir"] / "phase7_ablation_effects", dpi=cfg.get("figure_dpi", 300), pdf=True)


def fig_water(cfg: dict) -> bool:
    """Median and IQR of the predicted moisture change against added water (from the water box statistics)."""
    p = cfg["paths"]["tables_dir"] / "phase7_water_boxstats.csv"
    if not p.exists():
        return False
    st = pd.read_csv(p)
    order = [c for c in ["R"] + CONFIGS if c in set(st["config"])]
    fig, axes = plt.subplots(1, len(order), figsize=(2.3 * len(order), 3.8), sharey=True)
    for ax, c in zip(np.atleast_1d(axes), order):
        for s in sorted(st["sector"].unique()):
            g = st[(st["config"] == c) & (st["sector"] == s)].sort_values("added_litres")
            ax.errorbar(g["added_litres"], g["median"], yerr=[g["median"] - g["q1"], g["q3"] - g["median"]],
                        fmt="-o", ms=3, lw=1, capsize=2, color=SECTOR_COLORS[int(s)],
                        label=(f"S{int(s)}" if c == order[0] else None))
        ax.axhline(0, color=INK_2, lw=0.8)
        mono = bool(g["monotone"].iloc[0]) if len(g) else False
        ax.set_title(f"{c} ({'monotone' if mono else 'not constrained'})")
        ax.set_xlabel("added water (L)")
    np.atleast_1d(axes)[0].set_ylabel("predicted change in 24-h mean moisture (% VWC)")
    h, lab = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("Step 7.2 water response, seed 42 refits (median, bars = interquartile range)", color=INK)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    save(fig, cfg["paths"]["figures_dir"] / "phase7_water_response", dpi=cfg.get("figure_dpi", 300), pdf=True)
    return True


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    apply_style()
    fig_table3(cfg)
    fig_effects(cfg)
    print("figures: phase7_ablation_table3, phase7_ablation_effects"
          + (", phase7_water_response" if fig_water(cfg) else " (water figure: boxstats not yet present)"))


if __name__ == "__main__":
    main()
