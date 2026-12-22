import os
import pandas as pd
from dotenv import load_dotenv
from exa_py import Exa
from tickers import HK_STOCKS, KR_STOCKS

load_dotenv()
exa = Exa(os.getenv("EXA_API_KEY"))

all_stocks = {**HK_STOCKS, **KR_STOCKS}
rows = []

for ticker, name in all_stocks.items():
    try:
        results = exa.search_and_contents(
            name + " stock news",
            num_results=10,
            category="news",
            start_published_date="2026-12-11",
            text={"max_characters": 800},
        )
    except Exception as e:
        print("Problem with", name, ":", e)
        continue

    for r in results.results:
        rows.append({
            "ticker": ticker,
            "name": name,
            "title": r.title,
            "url": r.url,
            "published": r.published_date,
            "text": r.text,
        })
    print(name, ":", len(results.results), "articles")

news = pd.DataFrame(rows)
news.to_csv("news.csv", index=False)
print("Saved", len(news), "articles to news.csv")