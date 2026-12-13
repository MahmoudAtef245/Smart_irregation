"""Tests for the step 7.5 / purged-CV comparison helpers (synthetic frames, no records)."""
import pandas as pd

from src.evaluation.phase7_confirm75 import head_to_head, outcome2, reading


def _frame(vals: dict) -> pd.DataFrame:
    rows = []
    for c, (mae, f1) in vals.items():
        for s in (1, 2):
            for seed in (1, 2):
                for k in range(3):
                    rows.append({"config": c, "sector": s, "seed": seed, "fold": k, "MAE": mae + 0.01 * k,
                                 "RMSE": mae * 2, "F1_macro": f1, "Accuracy": f1, "R2": f1})
    return pd.DataFrame(rows)


def test_head_to_head_counts_pairs_in_the_right_direction() -> None:
    f = _frame({"X": (1.0, 0.9), "A": (1.5, 0.8)})
    h = head_to_head(f, "X", "A", [1, 2], "X − A")
    mae = h[(h["sector"] == 1) & (h["metric"] == "MAE")].iloc[0]
    assert abs(mae["mean difference"] + 0.5) < 1e-12 and mae["better in (seed-fold pairs)"] == "6/6"
    f1 = h[(h["sector"] == 2) & (h["metric"] == "F1_macro")].iloc[0]
    assert f1["better in (seed-fold pairs)"] == "6/6"


def test_reading_needs_lower_mae_and_more_than_half_the_cells() -> None:
    u = _frame({"X": (1.0, 0.7), "A": (1.5, 0.8)}).groupby(["config", "sector", "seed"]).mean(numeric_only=True).reset_index()
    r = reading(u, "X", "A", [1, 2], 4)
    assert r["cells x better"] == "2/8" and r["x beats y (pre-registered reading)"] is False
    u2 = _frame({"X": (1.0, 0.9), "A": (1.5, 0.8)}).groupby(["config", "sector", "seed"]).mean(numeric_only=True).reset_index()
    assert reading(u2, "X", "A", [1, 2], 4)["x beats y (pre-registered reading)"] is True


def test_outcome2_classifies_at_two_decimals() -> None:
    assert outcome2(0.974, 0.97, "F1_macro") == "tie"
    assert outcome2(0.976, 0.97, "F1_macro") == "win"
    assert outcome2(0.6049, 0.60, "MAE") == "tie"
    assert outcome2(0.616, 0.60, "MAE") == "loss"
