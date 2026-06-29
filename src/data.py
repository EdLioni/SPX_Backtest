"""Fetch and prepare SPX daily OHLC data."""

from __future__ import annotations

from datetime import date

import pandas as pd
import yfinance as yf

TICKER = "^GSPC"
SMA_WINDOW = 200


def fetch_spx(
    start: str | date,
    end: str | date | None = None,
) -> pd.DataFrame:
    """Download daily SPX OHLCV and return a cleaned DataFrame."""
    raw = yf.download(
        TICKER,
        start=start,
        end=end,
        auto_adjust=False,
        progress=False,
    )

    if raw.empty:
        raise ValueError(
            f"No data returned for {TICKER}. Check your date range and internet connection."
        )

    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    df = raw.rename(columns=str.title).copy()
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df = df.sort_index()

    required = {"Open", "High", "Low", "Close"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected columns: {sorted(missing)}")

    return df


def add_sma(df: pd.DataFrame, window: int = SMA_WINDOW) -> pd.DataFrame:
    """Add a simple moving average column using prior closes only."""
    out = df.copy()
    out[f"SMA_{window}"] = out["Close"].rolling(window=window, min_periods=window).mean()
    return out


def last_trading_days(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per calendar month: the last trading day in that month."""
    month_key = df.index.to_period("M")
    idx = df.groupby(month_key, sort=True).apply(lambda g: g.index[-1])
    return df.loc[idx]


def first_trading_days_next_month(df: pd.DataFrame) -> pd.Series:
    """Map each month-end trading date to the first trading day of the following month."""
    months = df.index.to_period("M").unique().sort_values()
    first_by_month = {period: df.index[df.index.to_period("M") == period][0] for period in months}

    month_keys = df.index.to_period("M")
    exit_dates = []
    for month in month_keys:
        next_month = month + 1
        exit_dates.append(first_by_month.get(next_month, pd.NaT))

    return pd.Series(exit_dates, index=df.index, name="exit_date")


def prepare_backtest_data(
    backtest_years: int = 4,
    sma_window: int = SMA_WINDOW,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Fetch SPX history with enough warmup for the SMA, then trim to the backtest window.

    Returns (daily_ohlc_with_sma, month_end_entry_rows_with_exit_dates).
    """
    warmup_days = sma_window + 30
    end = pd.Timestamp.today().normalize()
    start = end - pd.DateOffset(years=backtest_years, days=warmup_days)

    df = fetch_spx(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
    df = add_sma(df, window=sma_window)

    backtest_start = end - pd.DateOffset(years=backtest_years)
    month_ends = last_trading_days(df)
    month_ends = month_ends[month_ends.index >= backtest_start]

    entries = month_ends.copy()
    entries["exit_date"] = first_trading_days_next_month(df).reindex(entries.index)

    return df, entries
