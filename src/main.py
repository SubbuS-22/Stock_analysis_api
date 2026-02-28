import os
import time
import pandas as pd
from datetime import datetime

from .symbols import load_symbols
from .utils import chunk_list
from .config import BATCH_SIZE, OUTPUT_DIR
from .fetcher import fetch_full_snapshot


def run():
    symbols = load_symbols()

    # symbols = symbols[11:20]

    final_df = pd.DataFrame()

    for batch in chunk_list(symbols, BATCH_SIZE):
        df = fetch_full_snapshot(batch)

        if not df.empty:
            final_df = pd.concat([final_df, df], ignore_index=True)

        time.sleep(3)

    # print(final_df.head())

    filename = f"{OUTPUT_DIR}nse_eod_{datetime.now().date()}.csv"
    final_df.to_csv(filename, index=False)

    print(f"Saved {len(final_df)} rows to {filename}")


if __name__ == "__main__":
    run()