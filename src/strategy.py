"""Entry filters for the three strategy variants."""

from __future__ import annotations

from typing import Callable

import pandas as pd

from src.data import SMA_WINDOW

FilterFn = Callable[[pd.Series, str], bool]

SMA_COL = f"SMA_{SMA_WINDOW}"


def above_sma(row: pd.Series, sma_col: str = SMA_COL) -> bool:
    sma = row[sma_col]
    return pd.notna(sma) and row["Close"] > sma


def bottom_half(row: pd.Series, _sma_col: str = SMA_COL) -> bool:
    midpoint = (row["High"] + row["Low"]) / 2
    return row["Close"] < midpoint


def bottom_quarter(row: pd.Series, _sma_col: str = SMA_COL) -> bool:
    threshold = row["Low"] + 0.25 * (row["High"] - row["Low"])
    return row["Close"] < threshold


def combine(*checks: FilterFn) -> FilterFn:
    def merged(row: pd.Series, sma_col: str = SMA_COL) -> bool:
        return all(check(row, sma_col) for check in checks)

    return merged


STRATEGIES: dict[str, FilterFn] = {
    "Base Case": above_sma,
    "Bottom Half": combine(above_sma, bottom_half),
    "Bottom Quarter": combine(above_sma, bottom_quarter),
}
