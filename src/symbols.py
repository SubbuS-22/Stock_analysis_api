import pandas as pd
from .config import NSE_EQUITY_URL

def load_symbols():
    """
    Fetch full NSE equity list and return Yahoo-compatible tickers.
    """
    df = pd.read_csv(NSE_EQUITY_URL)
    # Filter only active equities
    df = df[df[" SERIES"] == "EQ"]
    # Clean column names (NSE CSV has spaces)
    df.columns = df.columns.str.strip()
    symbols = df["SYMBOL"].tolist()
    # Append .NS for Yahoo
    yahoo_symbols = [symbol + ".NS" for symbol in symbols]
    return yahoo_symbols