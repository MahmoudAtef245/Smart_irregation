"""Tests of the P8-D25 plausibility check (synthetic data only; no real result is read)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation import phase8_irrigation as ir


def _df(n: int = 400, irr: dict[int, float] | None = None, gap_rows: set[int] | None = None) -> pd.DataFrame:
    ts = pd.Series(pd.date_range("2025-01-01", periods=n, freq="10min"))
    if gap_rows:                                       # shift later rows by 2 h to make time gaps
        for g in sorted(gap_rows):
            ts.iloc[g:] = ts.iloc[g:] + pd.Timedelta("2h")
    mins = np.zeros(n)
    for i, m in (irr or {}).items():
        mins[i] = m
    sm = np.linspace(30, 20, n)
    w = np.array([1.1 * mins[i:i + 144].sum() for i in range(n)])
    tgt = np.array([sm[i:i + 144].mean() if i + 144 <= n else np.nan for i in range(n)])
    past = np.array([sm[max(0, i - 143):i + 1].mean() if i >= 143 else np.nan for i in range(n)])
    return pd.DataFrame({"ts": ts, "irrigation_duration_minutes": mins, "water_vol_to_24h": w,
                         "target_mean_24h": tgt, "sm_mean_24h": past, "soil_moisture": sm})


def test_events_merge_rows_within_60_min_and_split_after():
    df = _df(irr={150: 10, 151: 10, 155: 5, 170: 10})   # 150-155 within 60 min; 170 is 150 min after 155
    ev = ir.events(df)
    assert ev["t0"].tolist() == [150, 170]
    assert ev["irrigation_rows"].tolist() == [3, 1]
    assert ev["event_minutes"].tolist() == [25.0, 10.0]
    # V = litres in rows t0 ... t0+143 (includes the later event)
    assert np.isclose(ev["V_litres"].iat[0], 1.1 * 35)
    # dobs = target_mean_24h(t0) - sm_mean_24h(t0 - 1)
    r = ev.iloc[0]
    assert np.isclose(r["dobs"], df["target_mean_24h"].iat[150] - df["sm_mean_24h"].iat[149])


def test_events_split_by_time_gap_even_if_rows_adjacent():
    df = _df(irr={200: 10, 201: 10}, gap_rows={201})     # rows adjacent but 2 h 10 min apart in time
    assert ir.events(df)["t0"].tolist() == [200, 201]


def test_events_missing_values_dropped_and_counted():
    df = _df(irr={10: 10, 300: 10})                       # row 9 has no 24-h past mean; row 300 no 24-h future
    ev = ir.events(df)
    assert ev["used"].tolist() == [False, False]
    assert ev["bin"].isna().all()


def test_bin_edges_and_matching():
    assert ir.bin_label(11) == "(0, 22]" and ir.bin_label(22) == "(0, 22]" and ir.bin_label(22.1) == "(22, 49.5]"
    assert ir.bin_label(198) == "(165, 231]" and ir.bin_label(231.5) == "> 231"
    assert [ir.bin_minutes(ir.bin_label(v)) for v in (11, 33, 66, 132, 198, 300)] == [10, 30, 60, 120, 180, None]


def test_flag_rule():
    assert ir.flag(2.1, 1.0) == "predicted > 2 × observed"
    assert ir.flag(2.0, 1.0) == ""                        # not more than twice
    assert ir.flag(0.5, -0.2) == "observed effect not positive"
    assert ir.flag(0.0, -0.2) == ""
    assert ir.flag(np.nan, 1.0) == ""


def test_bins_table_reference_and_min_events():
    ev = pd.DataFrame({"t0": range(7), "used": [True] * 7, "dobs": [1.0, 1.2, 0.8, 1.1, 0.9, 3.0, 2.0],
                       "bin": ["(22, 49.5]"] * 5 + ["(99, 165]", "> 231"]})
    b = ir.bins_table(ev, ref=-0.5, n_ref=100, sector=1).set_index("bin (L)")
    assert b.loc["(22, 49.5]", "events"] == 5 and b.loc["(22, 49.5]", "compared"]
    assert np.isclose(b.loc["(22, 49.5]", "observed effect"], 1.0 + 0.5)
    assert not b.loc["(99, 165]", "compared"] and b.loc["(99, 165]", "note"] == "too few events"
    assert not b.loc["> 231", "compared"]
    nb = ir.bins_table(ev, ref=-0.5, n_ref=10, sector=1).set_index("bin (L)")   # < 30 reference rows
    assert not nb.loc["(22, 49.5]", "reference used"] and np.isclose(nb.loc["(22, 49.5]", "observed effect"], 1.0)


def test_predicted_and_compare_use_rows_without_planned_water():
    d = pd.DataFrame({"config": "X", "sector": 1, "minutes": 30, "row": [0, 1, 2, 3], "delta_vwc": [1.0, 2.0, 3.0, 4.0]})
    w = {1: np.array([0.0, 0.0, 50.0, 50.0])}
    p = ir.predicted(d, w)
    assert p["predicted median (all rows)"].iat[0] == 2.5 and p["predicted median (no planned water)"].iat[0] == 1.5
    bins = pd.DataFrame({"sector": [1], "bin (L)": ["(22, 49.5]"], "compared with (min)": [30], "events": [6],
                         "observed effect": [1.0], "reference used": [True], "compared": [True]})
    c = ir.compare(bins, p)
    assert c["flag (all rows)"].iat[0] == "predicted > 2 × observed" and c["flag (no planned water)"].iat[0] == ""
    assert np.isclose(c["ratio (all rows)"].iat[0], 2.5)
