"""Performance metrics for backtest results."""

from __future__ import annotations

import numpy as np
import pandas as pd


def max_drawdown(equity: pd.Series) -> float:
    if equity.empty:
        return 0.0
    running_max = equity.cummax()
    drawdown = (equity / running_max) - 1.0
    return float(drawdown.min())


def summarize(
    trades: pd.DataFrame,
    equity: pd.DataFrame,
    years: float,
) -> dict[str, float | int]:
    if trades.empty:
        return {
            "trades": 0,
            "total_return_pct": 0.0,
            "cagr_pct": 0.0,
            "win_rate_pct": 0.0,
            "avg_return_pct": 0.0,
            "max_drawdown_pct": 0.0,
            "sharpe": 0.0,
        }

    final_equity = float(equity["equity"].iloc[-1])
    total_return = final_equity - 1.0
    cagr = (final_equity ** (1.0 / years)) - 1.0 if years > 0 else 0.0
    wins = (trades["return"] > 0).sum()
    win_rate = wins / len(trades)
    avg_return = float(trades["return"].mean())
    mdd = max_drawdown(equity["equity"])

    trade_std = float(trades["return"].std(ddof=0))
    trades_per_year = len(trades) / years if years > 0 else 0.0
    sharpe = 0.0
    if trade_std > 0 and trades_per_year > 0:
        sharpe = (avg_return / trade_std) * np.sqrt(trades_per_year)

    return {
        "trades": int(len(trades)),
        "total_return_pct": total_return * 100.0,
        "cagr_pct": cagr * 100.0,
        "win_rate_pct": win_rate * 100.0,
        "avg_return_pct": avg_return * 100.0,
        "max_drawdown_pct": mdd * 100.0,
        "sharpe": float(sharpe),
    }


def metrics_table(results: dict[str, dict[str, float | int]]) -> pd.DataFrame:
    return pd.DataFrame(results).T
