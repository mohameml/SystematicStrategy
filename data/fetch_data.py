"""
Download daily prices for 20 popular US stocks (2020-01-01 to 2025-12-31)
and save as JSON with format:
    dict[date, dict[stock, price]]

Example:
{
  "2020-01-02": {"AAPL": 75.0875, "MSFT": 160.62, ...},
  ...
}

Notes:
- Uses yfinance (Yahoo Finance).
- Saves daily *Adj Close* by default (more consistent for splits/dividends).
- Dates included are trading days (no weekends/holidays).
"""

import json
from datetime import date
from typing import Dict, Any

import pandas as pd

# If you don't have it yet:
#   pip install yfinance pandas
import yfinance as yf


TICKERS = [
    "AAPL", "MSFT", "AMZN", "GOOGL", "META",
    "NVDA", "TSLA", "JPM", "JNJ", "V",
    "PG", "XOM", "UNH", "HD", "MA",
    "DIS", "PFE", "KO", "PEP", "INTC",
]

START = "2020-01-01"
END = "2025-12-31"  # yfinance end is inclusive in practice for daily, but we keep as requested

OUTFILE = "us20_prices_2020_2025.json"

USE_ADJ_CLOSE = True  # set False if you want raw Close prices


def main() -> None:
    # Download in one call (faster)
    df = yf.download(
        tickers=TICKERS,
        start=START,
        end=pd.to_datetime(END) + pd.Timedelta(days=1),  # make sure END day included if available
        interval="1d",
        auto_adjust=False,
        group_by="column",
        progress=True,
        threads=True,
    )

    if df.empty:
        raise RuntimeError("No data returned. Check internet access, tickers, or date range.")

    # Pick the price field
    field = "Adj Close" if USE_ADJ_CLOSE else "Close"
    if field not in df.columns:
        # When multiple tickers, columns are a MultiIndex sometimes: (field, ticker)
        # yfinance typically returns MultiIndex for multiple tickers.
        pass

    # Handle MultiIndex vs single-index columns
    if isinstance(df.columns, pd.MultiIndex):
        if field not in df.columns.levels[0]:
            raise KeyError(f"Field '{field}' not found in downloaded data columns.")
        prices = df[field].copy()
    else:
        # Single ticker case (shouldn't happen with 20 tickers, but safe)
        prices = df[[field]].copy()
        prices.columns = [TICKERS[0]]

    # Ensure we only keep requested tickers order (some may be missing)
    available = [t for t in TICKERS if t in prices.columns]
    missing = [t for t in TICKERS if t not in prices.columns]
    if missing:
        print(f"Warning: missing tickers (no data): {missing}")

    prices = prices[available]

    # Convert index to YYYY-MM-DD strings
    prices.index = pd.to_datetime(prices.index).date

    # Convert DataFrame -> dict[date][ticker] = price (float)
    # We'll omit NaNs for a given date/ticker (e.g., if a ticker IPO'ed later)
    out: Dict[str, Dict[str, float]] = {}
    for d, row in prices.iterrows():
        day_dict: Dict[str, float] = {}
        for t, v in row.items():
            if pd.notna(v):
                # round optionally (comment out if you want full precision)
                day_dict[t] = float(v)
        out[d.isoformat()] = day_dict

    # Save JSON
    with open(OUTFILE, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(out)} trading days to: {OUTFILE}")
    print(f"Tickers saved: {available}")


if __name__ == "__main__":
    main()
