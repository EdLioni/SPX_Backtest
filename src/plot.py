"""Chart equity curves for strategy comparison."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_equity_curves(
    curves: dict[str, pd.DataFrame],
    output_path: Path,
    title: str = "SPX Turn-of-Month Strategy Equity Curves (4-Year Backtest)",
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    for name, curve in curves.items():
        if curve.empty:
            continue
        ax.plot(curve.index, curve["equity"], label=name, linewidth=2)

    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Equity (starting = 1.0)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
