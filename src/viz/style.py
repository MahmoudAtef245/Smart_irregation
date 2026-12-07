"""One figure style for the whole project (colour-blind-safe, recessive chrome).

Categorical slots follow a fixed, validated order (never cycled). Sectors keep the
same colour in every figure. Agronomic classes use a diverging scheme: dry side red,
wet side blue, neutral grey at the Optimal midpoint.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CATEGORICAL: list[str] = [
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647",
]
SECTOR_COLORS: dict[int, str] = {s: CATEGORICAL[s - 1] for s in range(1, 6)}

# Diverging: Danger, Stress | Optimal (neutral) | Excess, Saturation
CLASS_COLORS: dict[str, str] = {
    "Danger": "#b0302f",
    "Stress": "#f0a3a0",
    "Optimal": "#bdbdbd",
    "Excess": "#84b9f3",
    "Saturation": "#1757ac",
}

INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
RETAINED = CATEGORICAL[0]
DISCARDED = CATEGORICAL[1]


def apply_style() -> None:
    """Set matplotlib rcParams for every project figure."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK_2,
        "axes.titlecolor": INK,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "lines.linewidth": 1.0,
        "savefig.bbox": "tight",
    })


def save(fig: plt.Figure, path: Path, dpi: int = 300, pdf: bool = False) -> None:
    """Save a figure as PNG (and optionally PDF), then close it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=dpi)
    if pdf:
        fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)
