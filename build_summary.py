import pandas as pd
from tickers import HK_STOCKS, KR_STOCKS

names = {**HK_STOCKS, **KR_STOCKS}

prices = pd.read_csv("prices.csv", parse_dates=["Date"])
hk = pd.read_csv("hk_scored.csv")
kr = pd.read_csv("kr_scored.csv")
news = pd.read_csv("news_scored.csv")

# social posts from both countries in one table
social = pd.concat([hk[["ticker", "score"]], kr[["ticker", "score"]]])

rows = []
for ticker, name in names.items():
    p = prices[prices["ticker"] == ticker].sort_values("Date")
    last20 = p.tail(20)

    s = social[social["ticker"] == ticker]["score"]
    n = news[news["ticker"] == ticker]["score"]

    social_score = s.mean() if len(s) > 0 else 0
    news_score = n.mean() if len(n) > 0 else 0
    combined = 0.5 * social_score + 0.5 * news_score

    if combined > 0.15:
        direction = "Bullish"
    elif combined < -0.15:
        direction = "Bearish"
    else:
        direction = "Neutral"

    rows.append({
        "exchange": "HKEX" if ticker.endswith(".HK") else "KRX",
        "ticker": ticker,
        "name": name,
        "current_price": round(p["Close"].iloc[-1], 2),
        "social_mentions": len(s),
        "news_articles": len(n),
        "social_score": round(social_score, 3),
        "news_score": round(news_score, 3),
        "combined_score": round(combined, 3),
        "direction": direction,
        "support": round(last20["Low"].min(), 2),
        "resistance": round(last20["High"].max(), 2),
    })

summary = pd.DataFrame(rows)
summary = summary.sort_values(["exchange", "social_mentions"], ascending=[True, False])
summary.to_csv("summary.csv", index=False)
print(summary.to_string(index=False))