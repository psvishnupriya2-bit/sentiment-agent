import yfinance as yf
import pandas as pd
from tickers import HK_STOCKS, KR_STOCKS

all_tickers = list(HK_STOCKS) + list(KR_STOCKS)
frames = []

for t in all_tickers:
    data = yf.download(t, period="1mo", interval="1d", auto_adjust=True)
    data.columns = data.columns.get_level_values(0)
    data = data.reset_index()
    data["ticker"] = t
    frames.append(data)

prices = pd.concat(frames)
prices.to_csv("prices.csv", index=False)
print("Saved", len(prices), "rows to prices.csv")
print(prices.groupby("ticker").size())
