import yfinance as yf
import pandas as pd
import os

stocks = ["AAPL", "MSFT", "GOOG", "AMZN", "TSLA", "META", "NVDA", "JPM", "NFLX", "IBM"]

dfs = []

for stock in stocks:
    df = yf.download(stock, start="2015-01-01", end="2024-01-01", group_by="column")

    # 🔥 flatten columns IF multi-index
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.reset_index()

    # 🔥 keep ONLY required columns
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]

    df["Ticker"] = stock

    dfs.append(df)

# combine properly
final_df = pd.concat(dfs, ignore_index=True)

# save
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
output_path = os.path.join(base_dir, "data", "stocks.csv")

final_df.to_csv(output_path, index=False)

print(final_df.head())
print(final_df.shape)