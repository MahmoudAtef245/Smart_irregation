"""Tests of the P8-D24 confirmation code (synthetic records and tables; no seeds 47-51 result is read)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.evaluation import phase8_confirm as pc
from src.models import phase7 as p7
from src.utils import load_config


@pytest.fixture(scope="module")
def cfg():
    return load_config("configs/phase8.yaml")


def _recs(cfg, drop=None, commit=pc.CODE_COMMIT):
    out = []
    for c in (pc.R24, pc.EPG):
        for s in cfg["phase8"]["pg_sectors"]:
            for seed in pc.CONF_SEEDS:
                for k in cfg["phase7"]["folds"]:
                    if (c, s, seed, k) != drop:
                        out.append({"config": c, "sector": s, "seed": seed, "fold": k, "key": f"{c}{s}{seed}{k}",
                                    "env": {"commit": commit}})
    return out


def test_conf_records_complete_set_accepted(cfg):
    assert len(pc.conf_records(cfg, _recs(cfg))) == 200


def test_conf_records_refuses_missing_task_and_other_commit(cfg):
    with pytest.raises(SystemExit):
        pc.conf_records(cfg, _recs(cfg, drop=(pc.R24, 1, 47, 0)))
    with pytest.raises(SystemExit):
        pc.conf_records(cfg, _recs(cfg, commit="0" * 40))


def test_purged_train_rows_match_the_run(cfg):
    """The refit uses exactly the purged outer training rows of phase7.run_task7."""
    from src.models import phase4
    d = p7.get_data(cfg, 2, "F1")
    tr, te = phase4.outer_folds(cfg, d, 47, False)[3]
    tr2, te2 = pc.purged_train_rows(cfg, d, 47, 3)
    assert np.array_equal(te, te2)
    assert np.array_equal(tr2, p7.strict_purge(tr, te, len(d["y"]), cfg["phase7"]["purge_rows"]))
    assert len(tr2) < len(tr)


def _f(res, e, p24):
    rows = []
    for name, vals in (("E-res", res), ("E", e), (pc.P24, p24)):
        for s, v in zip([1, 2, 4, 5], vals):
            for seed in pc.CONF_SEEDS:
                for k in range(5):
                    rows.append({"protocol": pc.PG_CONF, "config": name, "sector": s, "seed": seed, "fold": k, "MAE": v})
    return pd.DataFrame(rows)


def test_rule_needs_both_a_and_b(cfg):
    f = _f([1.0, 1.0, 1.0, 1.0], [1.1, 1.1, 1.1, 1.1], [1.2, 0.9, 1.2, 1.2])
    _, out = pc.rule_table(f, {"passes": True}, cfg)
    assert out["(a)"] and out["(b) water check passed"] and out["outcome"].startswith("R24")
    _, out = pc.rule_table(f, {"passes": False}, cfg)
    assert not out["(b) water check passed"] and out["outcome"].startswith("ET-Eng-M")


def test_rule_uses_four_sector_mean_strictly(cfg):
    # E-res loses S2 to Persist-24h but wins on the mean of four -> (a) holds
    f = _f([1.0, 1.0, 1.0, 1.0], [1.1, 1.1, 1.1, 1.1], [1.1, 0.5, 1.1, 1.4])
    _, out = pc.rule_table(f, {"passes": True}, cfg)
    assert out["(a)"]
    # a tie on the mean is not "lower"
    f = _f([1.0, 1.0, 1.0, 1.0], [1.0, 1.0, 1.0, 1.0], [2.0, 2.0, 2.0, 2.0])
    _, out = pc.rule_table(f, {"passes": True}, cfg)
    assert not out["(a) E-res mean < E mean"] and out["outcome"].startswith("ET-Eng-M")


def test_water_verdict(cfg):
    ident = pd.DataFrame({"config": pc.R24, "sector": np.repeat([1, 2, 4, 5], 5), "fold": list(range(5)) * 4,
                          "max_abs_diff_vs_recorded": 0.0, "reproduces": True})
    box = pd.DataFrame({"config": pc.R24, "sector": np.repeat([1, 2, 4, 5], 5),
                        "minutes": [10, 30, 60, 120, 180] * 4, "share_negative_pct": 0.0})
    assert pc.water_verdict(ident, box, pc.R24, cfg)["passes"]
    box2 = box.copy()
    box2.loc[3, "share_negative_pct"] = 0.1
    assert not pc.water_verdict(ident, box2, pc.R24, cfg)["passes"]
    ident2 = ident.copy()
    ident2.loc[0, "reproduces"] = False
    assert not pc.water_verdict(ident2, box, pc.R24, cfg)["passes"]
    assert not pc.water_verdict(ident.iloc[:-1], box, pc.R24, cfg)["passes"]     # a refit missing
