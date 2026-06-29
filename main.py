"""SPX turn-of-month backtest for three strategy variants."""

from pathlib import Path

import pandas as pd

from src.backtest import build_equity_curve, run_backtest
from src.data import SMA_WINDOW, prepare_backtest_data
from src.metrics import metrics_table, summarize
from src.plot import plot_equity_curves
from src.strategy import STRATEGIES

OUTPUT_DIR = Path("output")
BACKTEST_YEARS = 4


def main() -> None:
    print("Fetching SPX data and running backtests...\n")

    daily, entries = prepare_backtest_data(backtest_years=BACKTEST_YEARS)
    sma_col = f"SMA_{SMA_WINDOW}"

    curves: dict[str, pd.DataFrame] = {}
    metrics: dict[str, dict] = {}

    for name, should_enter in STRATEGIES.items():
        trades = run_backtest(daily, entries, should_enter, sma_col=sma_col)
        equity = build_equity_curve(trades)
        curves[name] = equity
        metrics[name] = summarize(trades, equity, years=BACKTEST_YEARS)

    summary = metrics_table(metrics)
    summary = summary.rename(
        columns={
            "trades": "Trades",
            "total_return_pct": "Total Return %",
            "cagr_pct": "CAGR %",
            "win_rate_pct": "Win Rate %",
            "avg_return_pct": "Avg Return/Trade %",
            "max_drawdown_pct": "Max Drawdown %",
            "sharpe": "Sharpe",
        }
    )

    chart_path = OUTPUT_DIR / "equity_curves.png"
    csv_path = OUTPUT_DIR / "metrics.csv"

    plot_equity_curves(curves, chart_path)
    summary.to_csv(csv_path, float_format="%.2f")

    pd.set_option("display.float_format", lambda value: f"{value:,.2f}")
    print("Performance summary (4-year backtest):")
    print(summary.to_string())
    print(f"\nSaved equity chart: {chart_path}")
    print(f"Saved metrics table: {csv_path}")


if __name__ == "__main__":
    main()
