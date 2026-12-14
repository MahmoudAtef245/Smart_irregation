"""Phase 8 step 8.2: reports/paper/phase8/PAPER_NUMBERS.md and paper_numbers.csv (the evidence map).

    python -m src.evaluation.phase8_paper_numbers

Every number in the key messages, the caveats and the captions is computed here from the paper tables written by
``src.evaluation.phase8_paper`` (or from the step 8.1 tables they come from), and listed with its source file and
selection. The text uses the wording fixed by the member (P8-D26 qualifiers, P8-D28 key message 5).
"""
from __future__ import annotations

import argparse
import re

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase8_paper import ENS, ETM, NAMES, P24, P_GR, P_PG, P_PGC, RES24, RESL, W_GR, paper_dir
from src.utils import PROJECT_ROOT, load_config

MSG5 = ("The monotone constraint guarantees the direction of the response to planned irrigation. Its magnitude is not "
        "reliably identified from these observational data: under the purged protocol the models predict much smaller "
        "rises than those observed after irrigation events, while under grouped CV some predicted rises are several "
        "times larger (R24, sector 1, +180 min: 7.25 vs 1.47 % VWC observed). Using the predicted magnitude to choose "
        "irrigation volumes would require dedicated validation, for example controlled irrigation experiments.")
OBS = ("The observed changes are noisy, are not adjusted for the conditions under which irrigation was applied, and do "
       "not grow with volume, so they are a plausibility reference, not ground truth.")


class Ev:
    """Collects (id, quantity, value, source, selection) rows; ``v`` returns the formatted value for the text."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def v(self, nid: str, quantity: str, value, source: str, selection: str, fmt: str = "{:.3f}") -> str:
        txt = fmt.format(value) if isinstance(value, (float, np.floating, int, np.integer)) else str(value)
        self.rows.append({"id": nid, "quantity": quantity, "value": txt, "source": source, "selection": selection})
        return txt


def build(cfg: dict) -> tuple[str, pd.DataFrame]:
    d = paper_dir(cfg)
    td = cfg["paths"]["tables_dir"]
    sv = pd.read_csv(d / "summary_all.csv", dtype={"sector": str})
    ab = pd.read_csv(d / "ablation_effects.csv")
    w = pd.read_csv(d / "water_response.csv")
    wo = pd.read_csv(d / "water_response_vs_observed.csv")
    bins = pd.read_csv(d / "observed_irrigation_bins.csv")
    be = pd.read_csv(d / "baselines_beats.csv")
    rc = pd.read_csv(d / "rare_class_training_rows.csv")
    msg81 = pd.read_csv(td / "phase8_81b_messages.csv")
    ev = Ev()
    S = "summary_all.csv"

    def mean(p: str, m: str, s: str = "1,2,4,5", metric: str = "MAE", col: str = "mean") -> float:
        g = sv[(sv["protocol"] == p) & (sv["model"] == m) & (sv["sector"] == s) & (sv["metric"] == metric)]
        if len(g) != 1:
            raise SystemExit(f"summary: {p} / {m} / S{s} / {metric}: {len(g)} rows")
        return float(g[col].iloc[0])

    sel = lambda p, m, s="1,2,4,5", metric="MAE": f"protocol = {p}; model = {m}; sector = {s}; metric = {metric}"  # noqa: E731

    # ------------------------------------------------------------------ headline
    head = {}
    for p, tag in [(P_PG, "42"), (P_PGC, "47")]:
        for m in [RES24, ETM, P24]:
            head[(tag, m)] = ev.v(f"H-{tag}-{m}", f"MAE, mean of sectors 1, 2, 4, 5, {p}, {m}", mean(p, m), S,
                                  sel(p, m))
    # ------------------------------------------------------------------ message 1: purge inflation
    rise = {}
    for m in [NAMES["A"], NAMES["B"], ETM, ENS, RES24, RESL]:
        pu, un = mean(P_PG, m), mean(P_GR, m)
        rise[m] = ev.v(f"M1-{m}", f"MAE rise under the purge, {m} (%): purged / grouped mean of sectors 1, 2, 4, 5 − 1",
                       100 * (pu / un - 1), S, f"{sel(P_PG, m)} vs {sel(P_GR, m)}", "{:.1f}")
    kept = msg81.loc[msg81["quantity"].str.startswith("purged runs: share of the outer training rows"), "value"].iloc[0]
    kept = ev.v("M1-kept", "share of the outer training rows kept after the purge (%), mean [min, max] over tasks",
                kept, "reports/tables/phase8_81b_messages.csv", "message 1, quantity 'purged runs: share …'")
    # ------------------------------------------------------------------ message 2: features and algorithm
    red = {}
    for lab, x, y in [("total", ETM, NAMES["A"]), ("feature", NAMES["B"], NAMES["A"]), ("algorithm", ETM, NAMES["B"])]:
        for p in [P_PG, P_GR]:
            red[(lab, p)] = ev.v(f"M2-{lab}-{'pg' if p == P_PG else 'gr'}",
                                 f"MAE reduction {x} vs {y} (%), mean of sectors 1, 2, 4, 5, {p}",
                                 100 * (1 - mean(p, x) / mean(p, y)), S, f"{sel(p, x)} vs {sel(p, y)}", "{:.1f}")
    # ------------------------------------------------------------------ message 3: Persist-24h under the purge
    def beats(p: str, m: str) -> str:
        g = be[(be["protocol"] == p) & (be["model"] == m) & (be["baseline"] == P24) & be["beats"]]
        return ", ".join(f"S{s}" for s in sorted(g["sector"])) or "none"

    b_res47 = ev.v("M3-res24-47", f"sectors where {RES24} beats {P24}, {P_PGC}", beats(P_PGC, RES24),
                   "baselines_beats.csv", f"protocol = {P_PGC}; model = {RES24}; baseline = {P24}; beats = True")
    b_res42 = ev.v("M3-res24-42", f"sectors where {RES24} beats {P24}, {P_PG}", beats(P_PG, RES24),
                   "baselines_beats.csv", f"protocol = {P_PG}; model = {RES24}; baseline = {P24}; beats = True")
    b_etm42 = ev.v("M3-etm-42", f"sectors where {ETM} beats {P24}, {P_PG}", beats(P_PG, ETM), "baselines_beats.csv",
                   f"protocol = {P_PG}; model = {ETM}; baseline = {P24}; beats = True")
    b_etm47 = ev.v("M3-etm-47", f"sectors where {ETM} beats {P24}, {P_PGC}", beats(P_PGC, ETM), "baselines_beats.csv",
                   f"protocol = {P_PGC}; model = {ETM}; baseline = {P24}; beats = True")
    s14 = be[(be["protocol"].isin([P_PG, P_PGC])) & (be["baseline"] == P24) & be["sector"].isin([1, 4]) & be["beats"]]
    none14 = ev.v("M3-s1s4", f"models that beat {P24} in S1 or S4 under the purge (seeds 42–46 and 47–51)",
                  ", ".join(sorted(set(s14["model"]))) or "none", "baselines_beats.csv",
                  f"protocol in purged; baseline = {P24}; sector in 1, 4; beats = True")
    # ------------------------------------------------------------------ message 4: the constraint (grouped CV only)
    def eff(name: str) -> tuple[str, str]:
        g = ab[(ab["protocol"] == P_GR) & ab["effect"].str.startswith(name) & (ab["metric"] == "MAE")]
        mu = ev.v(f"M4-{name}", f"{name} (grouped CV): MAE difference, mean over sectors (% VWC)",
                  g["mean_diff"].mean(), "ablation_effects.csv", f"protocol = {P_GR}; effect = {name}…; metric = MAE",
                  "{:+.4f}")
        rg = ev.v(f"M4-{name}-range", f"{name} (grouped CV): per-sector range (% VWC)",
                  f"{g['mean_diff'].min():+.4f} to {g['mean_diff'].max():+.4f}", "ablation_effects.csv",
                  f"protocol = {P_GR}; effect = {name}…; metric = MAE")
        return mu, rg

    c_et, c_et_r = eff("constraint effect, ET")
    c_xgb, c_xgb_r = eff("constraint effect, XGB")
    neg_un = {m: ev.v(f"M4-neg-{m}", f"largest share of test rows with a negative water response, {m} (%)",
                      w[(w["model"] == m) & (w["protocol"] == W_GR)]["share_negative_pct"].max(), "water_response.csv",
                      f"protocol = {W_GR}; model = {m}; max over sector × amount", "{:.1f}")
              for m in [NAMES["D"], NAMES["F"], NAMES["C"]]}
    mono = w[w["model"].isin([RES24, ETM, ENS, NAMES["A"], NAMES["B"], RESL, NAMES["E-w"], NAMES["E-f1sel"]])]
    neg_mono = ev.v("M4-neg-mono", "largest share of negative water responses over every constrained model and cell (%)",
                    mono["share_negative_pct"].max(), "water_response.csv", "constrained models, both protocols",
                    "{:.1f}")
    # ------------------------------------------------------------------ message 5: magnitude vs observed
    def pred(cid: str, s: int, mins: int) -> float:
        return float(wo[(wo["config"] == cid) & (wo["sector"] == s) & (wo["minutes"] == mins)]
                     ["predicted median (all rows)"].iloc[0])

    def obs(s: int, mins: int) -> float:
        return float(bins[(bins["sector"] == s) & (bins["compared with (min)"] == mins)]["observed effect"].iloc[0])

    r180 = ev.v("M5-res24-gr-s1-180", f"{RES24} grouped CV (seed 42), S1, +180 min: median predicted rise (% VWC)",
                pred("E-res", 1, 180), "water_response_vs_observed.csv", "config = E-res; sector = 1; minutes = 180",
                "{:.2f}")
    o180 = ev.v("M5-obs-s1-180", "observed effect, S1, bin (165, 231] L (+180 min) (% VWC)", obs(1, 180),
                "observed_irrigation_bins.csv", "sector = 1; compared with = 180", "{:.2f}")
    if (r180, o180) != ("7.25", "1.47"):
        raise SystemExit(f"key message 5 quotes 7.25 vs 1.47; the tables give {r180} vs {o180}")
    p5r = ev.v("M5-res24-pg-s5-60", f"{RES24} purged (seed 47), S5, +60 min: median predicted rise", pred("E-res-pg", 5, 60),
               "water_response_vs_observed.csv", "config = E-res-pg; sector = 5; minutes = 60", "{:.2f}")
    p5e = ev.v("M5-etm-pg-s5-60", f"{ETM} purged (seed 47), S5, +60 min: median predicted rise", pred("E-pg", 5, 60),
               "water_response_vs_observed.csv", "config = E-pg; sector = 5; minutes = 60", "{:.2f}")
    o5 = ev.v("M5-obs-s5-60", "observed effect, S5, bin (49.5, 99] L (+60 min)", obs(5, 60),
              "observed_irrigation_bins.csv", "sector = 5; compared with = 60", "{:.2f}")
    cmp_pg = wo[(wo["config"].isin(["E-res-pg", "E-pg"])) & (wo["observed effect"] > 0)]
    below = ev.v("M5-pg-below", "purged refits: compared cells with a positive observed effect in which the predicted "
                 "rise is below the observed effect", f"{int((cmp_pg['predicted median (all rows)'] < cmp_pg['observed effect']).sum())} of {len(cmp_pg)}",
                 "water_response_vs_observed.csv", "config in E-res-pg, E-pg; observed effect > 0")
    fl = wo[wo["flag (all rows)"].fillna("").str.startswith("predicted")]
    flags = ev.v("M5-flags", "cells with predicted > 2 × observed, by model (P8-D25 flags)",
                 "; ".join(f"{m} ({p}): {len(g)}" for (m, p), g in fl.groupby(["model", "protocol"])) or "none",
                 "water_response_vs_observed.csv", "flag (all rows) = predicted > 2 × observed")
    notpos = ev.v("M5-notpos", "compared bins (S1, S2, S4, S5) with an observed effect ≤ 0",
                  f"{int(((bins['compared']) & (bins['observed effect'] <= 0) & bins['sector'].isin([1, 2, 4, 5])).sum())} of "
                  f"{int(((bins['compared']) & bins['sector'].isin([1, 2, 4, 5])).sum())}", "observed_irrigation_bins.csv",
                  "compared = True; sector in 1, 2, 4, 5")
    # ------------------------------------------------------------------ message 6: rare classes
    z = rc[rc["class rows in purged training rows"] == 0]
    rare = ev.v("M6-rare", "test folds (sector, seed, fold) whose class has no rows in the purged training rows",
                "; ".join(f"S{s} {c}: {len(g)} folds, {RES24} F1 of the class "
                          f"{g[f'F1 of the class, {RES24}'].max():.2f} at most" for (s, c), g in z.groupby(["sector", "class"]))
                or "none", "rare_class_training_rows.csv", "class rows in purged training rows = 0")
    # ------------------------------------------------------------------ caveats of the main model
    n_gr = sum(mean(P_GR, ETM, str(s)) < mean(P_GR, RES24, str(s)) for s in cfg["sectors"])
    cav_gr = ev.v("C-grouped", f"sectors in which {ETM} has a lower grouped-CV MAE than {RES24} (seeds 42–46)",
                  f"{n_gr} of {len(cfg['sectors'])}", S, f"protocol = {P_GR}; sectors 1–5; metric = MAE")
    if n_gr != len(cfg["sectors"]):
        raise SystemExit("caveat 'under grouped CV ET-Eng-M is better in every sector' does not hold")
    f1s4 = {}
    for p, tag in [(P_PG, "42"), (P_PGC, "47")]:
        vals = {m: mean(p, m, "4", "F1_macro") for m in [RES24, ETM, P24]}
        f1s4[tag] = ev.v(f"C-f1s4-{tag}", f"F1-macro in S4, {p}: {RES24} / {ETM} / {P24}",
                         " / ".join(f"{vals[m]:.3f}" for m in [RES24, ETM, P24]), S, f"protocol = {p}; sector = 4; "
                         "metric = F1_macro")
        if min(vals, key=vals.get) != RES24:
            raise SystemExit(f"caveat 'lowest F1-macro in S4' does not hold for {p}: {vals}")
    cm = pd.read_csv(d / "confusion_purged.csv")
    tot = cm.groupby(["model", "sector", "true"])["count"].sum()
    absent = cm[cm.apply(lambda r: tot.get((r["model"], r["sector"], r["pred"]), 0) == 0, axis=1) & (cm["count"] > 0)]
    ab4 = absent[(absent["model"] == RES24) & (absent["sector"] == 4)].groupby("pred")["count"].sum()
    f1abs = ev.v("C-f1s4-absent", f"S4, purged seeds 42–46: rows {RES24} predicts into classes absent from the S4 target "
                 "(over 5 seeds)", ", ".join(f"{c}: {n}" for c, n in ab4.items()) or "none", "confusion_purged.csv",
                 f"model = {RES24}; sector = 4; pred = a class with no true rows")
    sd1 = {}
    for p, tag in [(P_PG, "42"), (P_PGC, "47")]:
        sd1[tag] = ev.v(f"C-sd-s1-{tag}", f"SD over seeds of the S1 MAE, {p}: {RES24} / {ETM}",
                        f"{mean(p, RES24, '1', col='sd'):.3f} / {mean(p, ETM, '1', col='sd'):.3f}", S,
                        f"protocol = {p}; sector = 1; metric = MAE; column sd")
    # ------------------------------------------------------------------ discussion: irrigation timing (P8-D31, P8-D32)
    it = pd.read_csv(td / "phase8_82_irrigation_timing.csv")
    itp = it[it["measure"] == "primary"]
    n_sup = int(itp["sector supports (primary)"].sum())
    timing_n = ev.v("D-timing", "sectors in which irrigation events start at lower soil moisture than the rows without "
                    "irrigation (pre-registered check P8-D31, primary measure)", f"{n_sup} of {len(itp)}",
                    "reports/tables/phase8_82_irrigation_timing.csv",
                    "measure = primary; column 'sector supports (primary)'")
    timing_s = ev.v("D-timing-sectors", "sector(s) where the P8-D31 check holds",
                    ", ".join(f"S{s}" for s in itp.loc[itp["sector supports (primary)"], "sector"]) or "none",
                    "reports/tables/phase8_82_irrigation_timing.csv", "measure = primary; sector supports = True")
    if bool(itp["data support (>= 3 of 5 sectors)"].iloc[0]):
        raise SystemExit("P8-D31 check is supported; the P8-D32 discussion wording no longer applies")
    # ------------------------------------------------------------------ text
    names = pd.DataFrame([(NAMES[k], k, desc) for k, desc in [
        ("E-res", "monotone Extra Trees on F1, residual target over the 24-h mean (arm R24); main model"),
        ("E", "monotone Extra Trees, F1; main comparison model"),
        ("ENS", "0.5 × XGB-Eng-M + 0.5 × ET-Eng-M"), ("A", "monotone XGBoost, F0"), ("B", "monotone XGBoost, F1"),
        ("C", "Extra Trees, F0"), ("D", "Extra Trees, F1 (= D-rt, identical in 125/125 tasks)"), ("F", "XGBoost, F1"),
        ("D-w", "ET-Eng with class weights"), ("E-w", "ET-Eng-M with class weights"),
        ("D-f1sel", "ET-Eng, F1-aware trial choice"), ("E-f1sel", "ET-Eng-M, F1-aware trial choice"),
        ("E-RL", "monotone Extra Trees on F1, residual over the last reading (arm RL); exploratory"),
        ("Ridge-Base", "Ridge, F0, extended alpha grid (Ridge-Base-ext)"),
        ("Ridge-Eng", "Ridge, F1, extended alpha grid (Ridge-Eng-ext)"),
        ("Persist-24h", "mean soil moisture of the past 24 h"), ("Persist-Last", "last soil-moisture reading")]],
        columns=["paper name", "record ID", "description"])
    req = {k: v for k, v in (l.split("==") for l in (PROJECT_ROOT / "requirements.txt").read_text().splitlines()
                             if "==" in l)}
    libs = ", ".join(f"{k} {req[k]}" for k in ["numpy", "pandas", "scikit-learn", "xgboost", "optuna", "shap", "scipy"]
                     if k in req)
    t = f"""# Paper numbers, methods and evidence map (step 8.2)

This file belongs to the paper material in `reports/paper/phase8/`. Every number in the key messages, the caveats
and the figure captions is listed in the **evidence map** (§8, also `paper_numbers.csv`) with its source file and
selection. The paper is a self-contained study of our own models on one public dataset. It makes **no comparison
with any other study's results** (P8-D22). **Data:** the multi-sector precision-irrigation dataset on Mendeley Data,
DOI 10.17632/c837v6p8ph, CC BY 4.0 (cited as the data source; the target definition and the class thresholds are
taken from the dataset documentation).

## 1. Names

{df_to_markdown(names)}

Purged results carry "(purged)" where the protocol is not otherwise clear.

## 2. Main model and its caveats

**Main model: {RES24}**, chosen by the pre-registered rule P8-D24 on fresh seeds. **Main comparison model: {ETM}.**

| | {RES24} | {ETM} | {P24} |
|---|---|---|---|
| purged CV, seeds 42–46: MAE, mean of S1, S2, S4, S5 (% VWC) | {head[('42', RES24)]} | {head[('42', ETM)]} | {head[('42', P24)]} |
| purged CV, seeds 47–51 (confirmation): same | {head[('47', RES24)]} | {head[('47', ETM)]} | {head[('47', P24)]} |

Caveats, stated wherever {RES24} is presented:
1. It was **defined after the step 8.1 results** and then **confirmed on fresh seeds 47–51** under the pre-registered rule.
2. **Its margin over {P24} is small:** mean MAE {head[('47', RES24)]} vs {head[('47', P24)]} on seeds 47–51. Under the
   "beats" rule (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs) it beats {P24} only in **{b_res47}** there
   ({b_res42} on seeds 42–46).
3. **Under grouped CV, {ETM} is better in every sector** (lower MAE in {cav_gr} sectors, seeds 42–46).
4. **It has the lowest F1-macro of the three in S4** ({RES24} / {ETM} / {P24}: {f1s4['42']} on seeds 42–46,
   {f1s4['47']} on seeds 47–51). Part of the gap comes from a few rows predicted into a class that does not occur in
   the S4 target ({f1abs} rows over five seeds); in each fold where this happens the class enters the macro average
   with F1 = 0 (`per_class_f1.md`, `confusion_purged.csv`).
5. **It is much more stable across seeds than {ETM} in S1** (SD of the S1 MAE, {RES24} / {ETM}: {sd1['42']} on seeds
   42–46, {sd1['47']} on seeds 47–51).

## 3. Key messages (with the P8-D26 qualifiers and the P8-D28 wording)

1. **Grouped CV is optimistic for these data; the purge raises every trained model's error.** MAE rise under the
   purge (mean of S1, S2, S4, S5): {NAMES['A']} +{rise[NAMES['A']]} %, {NAMES['B']} +{rise[NAMES['B']]} %, {ETM}
   +{rise[ETM]} %, {ENS} +{rise[ENS]} %; {RES24} +{rise[RES24]} %, {RESL} +{rise[RESL]} %. *Qualifier:* the purge also
   removes training rows ({kept} % kept, mean [min, max] over purged tasks), so part of every rise may come from less
   training data. The residual models lose the same share of training rows, but their error rises only
   {rise[RES24]}–{rise[RESL]} %; this **suggests** that most of {ETM}'s {rise[ETM]} % rise comes from leakage rather
   than from less training data. This is an indication, not a proof.
2. **Engineered inputs and the choice of algorithm both matter.** Under the purge, {ETM} has {red[('total', P_PG)]} %
   lower MAE than {NAMES['A']} (feature effect, {NAMES['B']} vs {NAMES['A']}: {red[('feature', P_PG)]} %; algorithm
   effect, {ETM} vs {NAMES['B']}: {red[('algorithm', P_PG)]} %). Under grouped CV: {red[('total', P_GR)]} %,
   {red[('feature', P_GR)]} % and {red[('algorithm', P_GR)]} %.
3. **Persistence of the 24-h mean is a strong baseline under the purge.** Models that beat {P24} in S1 or S4 under
   the purge, on either seed set: {none14}. {ETM} beats it in {b_etm42} (seeds 42–46) and {b_etm47} (seeds 47–51);
   {RES24} in {b_res42} (seeds 42–46) and {b_res47} (seeds 47–51). *Qualifier:* for the step 8.1 models {P24} matches or beats the trees in S1, S4 and S5; the residual
   models (proposed after step 8.1) beat it in S5.
4. **The monotone constraint costs almost no accuracy and removes wrong-signed water responses.** Grouped CV only:
   no unconstrained model was run with the purge. MAE difference constrained − unconstrained: Extra Trees
   {c_et} % VWC (per sector {c_et_r}), XGBoost {c_xgb} ({c_xgb_r}). Unconstrained models lower the prediction when
   water is added in up to {neg_un[NAMES['D']]} % ({NAMES['D']}), {neg_un[NAMES['F']]} % ({NAMES['F']}) and
   {neg_un[NAMES['C']]} % ({NAMES['C']}) of test rows; constrained models in {neg_mono} %.
5. **Response to planned irrigation.** {MSG5} {OBS} *Qualifier:* the response is learned from observational data
   and not validated as causal. (Numbers: purged refits, S5 +60 min: {RES24} {p5r}, {ETM} {p5e}, observed {o5} % VWC;
   in {below} compared cells with a positive observed effect the purged prediction is below the observed effect;
   flags predicted > 2 × observed: {flags}; observed effect ≤ 0 in {notpos} compared bins.)
6. **Rare classes drive the F1-macro behaviour.** Under the purge, a class with no rows in a fold's training rows
   cannot be predicted from that fold: {rare}.

**Discussion point: cause of the wrong-signed water responses (P8-D31, P8-D32).** Unconstrained models, and Ridge,
which is not monotone, sometimes lower the prediction when water is added. One possible explanation is that
irrigation tends to be applied to dry soil, so that a naive model learns that more water means drier soil. A check
fixed in advance (P8-D31: soil moisture in the row before each irrigation event vs the rows without irrigation;
supported if it holds in at least 3 of 5 sectors) supported this in **{timing_n} sectors** ({timing_s}). The cause
of the wrong-signed responses therefore **remains open**.

## 4. Exploratory section: {RESL}

{RESL} (residual over the last reading) was proposed together with {RES24} after the step 8.1 results. It is
reported with its seeds 42–46 results (purged and grouped CV; `exploratory_res_last.md`) and was **not confirmed on
fresh seeds**. Purged mean MAE of S1, S2, S4, S5: {ev.v('X-resl', f'MAE, {P_PG}, {RESL}', mean(P_PG, RESL), S, sel(P_PG, RESL))}.

## 5. Methods

- **Data:** the published preprocessed file of each sector (rows, period: `dataset_overview.md`). **Target:**
  `target_mean_24h`, the mean soil moisture (% VWC) of rows t … t+143 of the published file, row t included.
  **Classes** (F1-macro and accuracy, and stratification only): Danger, Stress, Optimal, Excess, Saturation from the
  sector thresholds PWP, MADP, FC, SP of the dataset documentation, left-closed intervals.
- **Models:** one model per sector; inputs F0 (base) and F1 (base + engineered past-data features); see
  `experimental_design.md`. Monotone constraint +1 on `water_vol_to_24h` (planned water in the next 24 h, the only
  input from after t). {RES24}: the model learns y − o(t), o(t) = `sm_mean_24h`(t) (or `soil_moisture`(t) where
  missing); the prediction o(t) + tree output stays monotone in water because o(t) does not depend on water.
- **Search spaces** (`src/models/zoo.py`, `suggest`): Extra Trees n_estimators 100–500 (step 50), max_depth 3–16,
  min_samples_leaf 1–50 (log), max_features 0.3–1.0; XGBoost n_estimators 50–600 (step 25), max_depth 2–8,
  learning_rate 0.01–0.3 (log), subsample 0.5–1.0, colsample_bytree 0.5–1.0, min_child_weight 1–20 (log),
  reg_lambda 10⁻³–10 (log); Ridge alpha 10⁻³ … 10⁵ in half-decade steps (17 values). **30 Optuna TPE trials**
  on the mean inner MAE.
- **Cross-validation:** 5 outer folds of 3-day groups, stratified on the target class (StratifiedGroupKFold), 3
  inner folds; seeds 42–46, confirmation 47–51. **Purged CV:** 143 rows removed on each side of every test block from
  the outer and the inner training rows; sector 3 is not estimable under the purge.
- **Metrics:** MAE, RMSE, R², F1-macro (over the classes present in the true or predicted labels), accuracy,
  maximum absolute error, bias; per fold, then the mean over folds per seed, then the mean ± SD over seeds per
  sector; "mean of S1, S2, S4, S5" = unweighted mean of the four sectors. "Beats" = lower mean MAE and better in at
  least 20 of 25 seed–fold pairs.
- **Water response:** refits of recorded fold models from their recorded hyperparameters, used only if they
  reproduce their recorded test predictions exactly; +10, +30, +60, +120, +180 min × 1.1 L/min added to the planned
  water. Grouped-CV refits seed 42 and purged refits seed 47 on Kaggle; Ridge refits seed 42 on the laptop.
  **Observed response:** P8-D25 (events, bins, reference drift).
- **SHAP:** TreeExplainer on the refitted purged seed-42 fold models, up to 500 test rows per fold.
- **Software:** Python (laptop 3.11; Kaggle 3.13), {libs} (`requirements.txt`; every Kaggle record stores its
  environment). Kaggle sessions: CPU, 4 cores.

## 6. Limitations

- Cross-validation estimates only; there is no held-out test period in this protocol.
- The purged numbers are the primary result; grouped CV is optimistic. Sector 3 is not estimable under the purge.
- Rare classes with no training rows in the folds that test them make F1-macro unstable in S3 and S4.
- With the clock-time target and a chronological split, the models were not distinguishable from persistence
  (`REPORT.md` §6).
- **Water response:** {MSG5} {OBS}
- The irrigation-decision layer is not built.
- F1-macro definition choices: macro over the classes present; fold mean, not pooled.
- One dataset, one season, one site.

## 7. Future work

- **Controlled irrigation experiments** to measure the soil-moisture response to irrigation volume directly, as the
  basis for any use of the predicted magnitude in irrigation decisions.
- A held-out later season; the irrigation-decision layer.

## 8. Evidence map

"""
    ev_df = pd.DataFrame(ev.rows)
    t += df_to_markdown(ev_df) + "\n\nAll sources are in `reports/paper/phase8/` unless a path is given.\n"
    return t, ev_df


def run(cfg: dict) -> None:
    d = paper_dir(cfg)
    t, ev = build(cfg)
    (d / "PAPER_NUMBERS.md").write_text(t, encoding="utf-8")
    ev.to_csv(d / "paper_numbers.csv", index=False)
    if re.search(r"Adamo|Table 3", t):
        raise SystemExit("PAPER_NUMBERS.md mentions another study (P8-D22)")
    print(f"PAPER_NUMBERS.md: {len(ev)} numbers in the evidence map")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
