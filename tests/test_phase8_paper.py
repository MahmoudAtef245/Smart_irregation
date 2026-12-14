"""Step 8.2 (P8-D28 ... P8-D30): paper tables, refits and figures."""
from __future__ import annotations

import copy
import re

import numpy as np
import pandas as pd
import pytest

from src.evaluation import phase8_paper as P
from src.utils import PROJECT_ROOT, load_config

CFG = load_config("configs/phase8.yaml")
PAPER = PROJECT_ROOT / CFG["phase8"]["paper"]["out_dir"]


def _tiny_folds() -> pd.DataFrame:
    rows = []
    for seed in [1, 2, 3]:
        for k in [0, 1]:
            for mdl, mae in [("X", 1.0 + 0.1 * seed + k), ("Y", 2.0 + 0.1 * seed + k)]:
                for s in [1, 2, 4, 5]:
                    rows.append({"protocol": P.P_PG, "model": mdl, "sector": s, "seed": seed, "fold": k,
                                 **{m: mae for m in P.ALL_METRICS}})
    return pd.DataFrame(rows)


def test_summary_four_sector_mean_and_sd() -> None:
    sv = P.summary(_tiny_folds())
    g = sv[(sv["model"] == "X") & (sv["sector"] == "1,2,4,5") & (sv["metric"] == "MAE")].iloc[0]
    # per seed: fold mean = 1.0 + 0.1 seed + 0.5, the same in every sector
    assert g["mean"] == pytest.approx(1.7) and g["sd"] == pytest.approx(0.1) and g["n_seeds"] == 3


def test_summary_needs_all_four_sectors() -> None:
    f = _tiny_folds()
    f = f[~((f["model"] == "Y") & (f["sector"] == 5))]
    sv = P.summary(f)
    assert sv[(sv["model"] == "Y") & (sv["sector"] == "1,2,4,5")].empty


def test_paper_numbers_match_the_rule() -> None:
    """The four-sector means in the paper equal the P8-D24 rule values (phase8_81c_rule.csv), to full precision."""
    sv = pd.read_csv(PAPER / "summary_all.csv")
    rule = pd.read_csv(CFG["paths"]["tables_dir"] / "phase8_81c_rule.csv").iloc[0]
    for mdl, col in [(P.RES24, "mean MAE E-res (sectors 1, 2, 4, 5)"), (P.ETM, "mean MAE E (sectors 1, 2, 4, 5)"),
                     (P.P24, "mean MAE Persist-24h (sectors 1, 2, 4, 5)")]:
        v = sv[(sv["protocol"] == P.P_PGC) & (sv["model"] == mdl) & (sv["sector"] == "1,2,4,5")
               & (sv["metric"] == "MAE")]["mean"].iloc[0]
        assert v == pytest.approx(rule[col], abs=1e-12)


def test_grouped_ablation_matches_phase7_decomposition() -> None:
    ab = pd.read_csv(PAPER / "ablation_effects.csv")
    old = pd.read_csv(CFG["paths"]["tables_dir"] / "phase7_ablation_decomposition.csv")
    old = old[old["effect"].str.startswith("feature effect, XGB-mono") & (old["metric"] == "MAE")
              & old["sector"].astype(str).str.isdigit()].astype({"sector": int})
    new = ab[(ab["protocol"] == P.P_GR) & ab["effect"].str.startswith("feature effect") & (ab["metric"] == "MAE")]
    m = old.merge(new, on="sector")
    assert len(m) == 5
    np.testing.assert_allclose(m["mean_diff_x"], m["mean_diff_y"], atol=1e-12)


def test_every_water_cell_comes_from_reproducing_refits() -> None:
    w = P.water_long(CFG)
    n = w["refits"].str.split("/")
    assert (n.str[0] == n.str[1]).all() and (w["max_refit_diff"] == 0).all()
    t = pd.read_csv(PAPER / "water_response.csv")
    assert set(t["model"]) >= {P.RES24, P.ETM, "Ridge-Base", "Ridge-Eng"}
    s = (PAPER / "water_response.md").read_text(encoding="utf-8")
    assert s.count("no water input") == 2 and "not a pass" in s


def test_shap_refuses_non_reproducing_refits(tmp_path) -> None:
    cfg = copy.deepcopy(CFG)
    cfg["paths"]["tables_dir"] = tmp_path
    ident = pd.DataFrame([{"config": c, "sector": s, "seed": 42, "fold": k, "max_abs_diff_vs_recorded": 0.0,
                           "reproduces": True} for c in ["E-res-pg", "E-pg"] for s in [1, 2, 4, 5] for k in range(5)])
    vals = pd.DataFrame([{"config": c, "sector": s, "fold": k, "feature": "x", "mean_abs_shap": 1.0, "rows": 5}
                         for c in ["E-res-pg", "E-pg"] for s in [1, 2, 4, 5] for k in range(5)])
    ident.to_csv(tmp_path / "phase8_82_shap_identity_a.csv", index=False)
    vals.to_csv(tmp_path / "phase8_82_shap_a.csv", index=False)
    out, idf, _ = P.t_shap(cfg, "a")
    assert len(idf) == 40 and set(out["model"]) == {P.RES24, P.ETM}
    bad = ident.copy()
    bad.loc[0, "reproduces"] = False
    bad.to_csv(tmp_path / "phase8_82_shap_identity_b.csv", index=False)
    vals.to_csv(tmp_path / "phase8_82_shap_b.csv", index=False)
    with pytest.raises(SystemExit):
        P.t_shap(cfg, "b")
    # per configuration: E-res-pg from a, E-pg from b would include the bad E-res-pg row only if taken from b
    out, idf, _ = P.t_shap(cfg, "E-res-pg=a,E-pg=b")
    assert set(idf["platform"]) == {"a", "b"}
    with pytest.raises(SystemExit):
        P.t_shap(cfg, "E-res-pg=b,E-pg=a")


def test_ridge_water_refit_reproduces_its_record() -> None:
    from src.evaluation.phase8_refit import ridge_records, ridge_water_task
    rec = next(r for r in ridge_records(CFG) if r["config"] == "Ridge-Eng-ext-pg" and r["sector"] == 2)
    ident, out = ridge_water_task(CFG, rec)
    assert ident["reproduces"] and ident["max_abs_diff_vs_recorded"] <= CFG["phase8"]["paper"]["refit_tol"]
    assert [int(o["minutes"].iloc[0]) for o in out] == CFG["phase7"]["water"]["minutes"]


def test_figures_names_palette_and_captions() -> None:
    from src.viz import phase8_figures as F
    assert F.COLOR[P.P24] == F.GREY and F.COLOR[P.PL] == F.GREY
    allowed = set(F.OKABE_ITO.values()) | {F.GREY}
    assert set(F.COLOR.values()) <= allowed
    models = [m for m in F.COLOR if m not in (P.P24, P.PL, "observed")]
    assert len({F.COLOR[m] for m in models}) == len(models)          # one fixed colour per configuration
    d = PROJECT_ROOT / CFG["phase8"]["paper"]["fig_dir"]
    stems = {p.stem for p in d.glob("*.png")}
    assert stems == {p.stem for p in d.glob("*.pdf")} and len(stems) >= 10
    assert not [s for s in stems if re.search(r"(fig|figure)[_ ]?\d|^\d", s, re.I)]
    cap = (d / "captions.md").read_text(encoding="utf-8")
    assert all(f"`{s}`" in cap for s in stems)
    assert "Adamo" not in cap and "Table 3" not in cap                 # P8-D22: no comparison with other studies


def _timing_df() -> pd.DataFrame:
    """Two events (rows 3-4 and 15; more than 60 min apart) on dry soil (10), other rows wet (30); planned water from row 0."""
    n = 20
    sm = np.full(n, 30.0)
    sm[[2, 14]] = 10.0
    mins = np.zeros(n)
    mins[[3, 4, 15]] = 10
    ts = pd.date_range("2025-03-01", periods=n, freq="10min")
    w = np.array([1.1 * mins[t:t + 144].sum() for t in range(n)])
    return pd.DataFrame({"ts": ts, "soil_moisture": sm, "sm_mean_24h": sm, "target_mean_24h": sm,
                         "irrigation_duration_minutes": mins, "water_vol_to_24h": w})


def test_irrigation_timing_uses_the_row_before_each_event() -> None:
    from src.evaluation.phase8_irrigation_timing import support, timing
    tab = pd.DataFrame(timing(_timing_df(), 1))
    p = tab[tab["measure"] == "primary"].iloc[0]
    assert p["n A"] == 2 and p["median A"] == 10.0 and p["median B"] == 30.0
    assert p["n B"] == 20 - 3 - 2                     # irrigation rows and the rows before events are excluded
    assert p["share of A below median B (%)"] == 100.0
    assert bool(support(tab)["supports"].iloc[0])


def test_irrigation_timing_rule_needs_both_conditions() -> None:
    from src.evaluation.phase8_irrigation_timing import support
    tab = pd.DataFrame([{"sector": s, "measure": "primary", "median A - median B": d, "share of A below median B (%)": sh}
                        for s, d, sh in [(1, -1.0, 60.0), (2, -1.0, 40.0), (3, 1.0, 60.0), (4, 0.0, 90.0)]])
    assert list(support(tab)["supports"]) == [True, False, False, False]


def test_paper_wording_after_p8_d32() -> None:
    """P8-D32: caption wording of the SHAP scale and the 1-of-5 discussion point, both from the recorded tables."""
    cap = (PROJECT_ROOT / CFG["phase8"]["paper"]["fig_dir"] / "captions.md").read_text(encoding="utf-8")
    assert "7–10 times smaller (9.7 for the largest input, 7.3 for the sum" in cap
    pn = (PAPER / "PAPER_NUMBERS.md").read_text(encoding="utf-8")
    assert "supported this in **1 of 5 sectors** (S3)" in pn and "**remains open**" in pn
    assert "in season" not in pn.lower() and "in-season" not in pn.lower()     # the post-hoc result stays out
