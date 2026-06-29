# SPX Turn-of-Month Backtest

4-year backtest of a monthly SPX strategy using free data fetched at runtime.

## Strategy

- **Entry:** Buy at the close on the last trading day of each month
- **Exit:** Sell at the close on the first trading day of the following month
- **Global filter:** Enter only when the entry-day close is above the 200-day SMA

Three variants are tested:

1. **Base Case** - SMA filter only
2. **Bottom Half** - also require `Close < (High + Low) / 2`
3. **Bottom Quarter** - also require `Close < Low + 0.25 * (High - Low)`

## Requirements

- Python 3.10+
- Internet connection (data is downloaded via yfinance)

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Outputs

After running, check the `output/` folder:

- `equity_curves.png` - equity curves for all three strategies
- `metrics.csv` - summary performance table

## Data

Daily OHLC data for the S&P 500 index (`^GSPC`) is fetched automatically from Yahoo Finance using [yfinance](https://github.com/ranaroussi/yfinance).

The script downloads extra history before the 4-year window so the 200-day SMA is valid on the first backtest entry.

## Project structure

```text
main.py
requirements.txt
src/
    data.py       # data download and calendar logic
    strategy.py   # entry filters
    backtest.py   # trade simulation
    metrics.py    # performance stats
    plot.py       # equity curve chart
```
