"""Simulate turn-of-month trades and build equity curves."""

from __future__ import annotations

import pandas as pd

from src.data import SMA_WINDOW
from src.strategy import FilterFn

SMA_COL = f"SMA_{SMA_WINDOW}"


def run_backtest(
    daily: pd.DataFrame,
    entries: pd.DataFrame,
    should_enter: FilterFn,
    sma_col: str = SMA_COL,
) -> pd.DataFrame:
    """Return one row per executed trade."""
    trades: list[dict] = []

    for entry_date, row in entries.iterrows():
        exit_date = row["exit_date"]
        if pd.isna(exit_date) or exit_date not in daily.index:
            continue
        if not should_enter(row, sma_col):
            continue

        entry_price = float(row["Close"])
        exit_price = float(daily.loc[exit_date, "Close"])
        trade_return = (exit_price / entry_price) - 1.0

        trades.append(
            {
                "entry_date": entry_date,
                "exit_date": exit_date,
                "entry_price": entry_price,
                "exit_price": exit_price,
                "return": trade_return,
            }
        )

    if not trades:
        return pd.DataFrame(
            columns=["entry_date", "exit_date", "entry_price", "exit_price", "return"]
        )

    return pd.DataFrame(trades)


def build_equity_curve(trades: pd.DataFrame) -> pd.DataFrame:
    """Compound trade returns into an equity curve marked at each exit date."""
    if trades.empty:
        return pd.DataFrame(columns=["date", "equity"])

    equity = 1.0
    rows = [{"date": trades.iloc[0]["entry_date"], "equity": equity}]

    for _, trade in trades.iterrows():
        equity *= 1.0 + trade["return"]
        rows.append({"date": trade["exit_date"], "equity": equity})

    curve = pd.DataFrame(rows)
    curve["date"] = pd.to_datetime(curve["date"])
    return curve.set_index("date")
