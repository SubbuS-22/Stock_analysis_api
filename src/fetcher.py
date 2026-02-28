import yfinance as yf
import pandas as pd
import time
from .config import PERIOD, INTERVAL


# -----------------------------
# PRICE DATA (Batch Optimized)
# -----------------------------

def fetch_price_batch(symbols):
    """
    Fetch last completed daily candle for a batch of symbols.
    Returns DataFrame with OHLCV.
    """

    df = yf.download(
        tickers=symbols,
        period=PERIOD,
        interval=INTERVAL,
        group_by="ticker",
        auto_adjust=False,
        threads=True,
        progress=False
    )

    results = []

    for symbol in symbols:
        try:
            stock_df = df[symbol]

            if stock_df.empty:
                continue

            last_row = stock_df.iloc[-1]

            results.append({
                "symbol": symbol,
                "date": stock_df.index[-1].date(),
                "open": last_row.get("Open"),
                "high": last_row.get("High"),
                "low": last_row.get("Low"),
                "close": last_row.get("Close"),
                "adj_close": last_row.get("Adj Close"),
                "volume": last_row.get("Volume")
            })

        except Exception:
            continue

    return pd.DataFrame(results)


# ----------------------------------
# FUNDAMENTALS (Slower - Per Symbol)
# ----------------------------------

def fetch_fundamentals(symbol, sleep_time=0.2):
    """
    Fetch fundamental metrics for a single stock.
    Sleep added to reduce throttling risk.
    """

    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        fundamentals = {
            "symbol": symbol,
            "pe_trailing": info.get("trailingPE"),
            "pe_forward": info.get("forwardPE"),
            "pb_ratio": info.get("priceToBook"),
            "roe": info.get("returnOnEquity"),
            "roa": info.get("returnOnAssets"),
            "eps": info.get("trailingEps"),
            "book_value": info.get("bookValue"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "market_cap": info.get("marketCap"),
            "enterprise_value": info.get("enterpriseValue"),
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
            "gross_margin": info.get("grossMargins"),
            "operating_margin": info.get("operatingMargins"),
            "net_margin": info.get("profitMargins"),
            "dividend_yield": info.get("dividendYield"),
        }

        time.sleep(sleep_time)  # throttle protection

        return fundamentals

    except Exception:
        return {"symbol": symbol}


def fetch_fundamentals_batch(symbols):
    """
    Fetch fundamentals for multiple symbols.
    NOTE: Slower than price batch.
    """

    results = []

    for symbol in symbols:
        data = fetch_fundamentals(symbol)
        results.append(data)

    return pd.DataFrame(results)


# ----------------------------------
# COMBINED FETCH (Optional)
# ----------------------------------

def fetch_full_snapshot(symbols):
    """
    Fetch price + fundamentals and merge.
    Intended for smaller universes (e.g., F&O list).
    """

    price_df = fetch_price_batch(symbols)
    fundamentals_df = fetch_fundamentals_batch(symbols)

    # print(price_df.head())
    # print(fundamentals_df.head())

    merged = price_df.merge(
        fundamentals_df,
        on="symbol",
        how="left"
    )

    # print(merged.head())

    return merged