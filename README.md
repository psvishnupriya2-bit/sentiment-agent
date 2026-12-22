# Social Sentiment Price Prediction (HKEX and KRX)

A Python pipeline that collects social posts and news about 10 stocks, scores
the sentiment, builds a visual report, and predicts the next-day price (n+1).

## Stocks
- Hong Kong (HKEX): Tencent, Alibaba, HSBC, Meituan, Xiaomi
- Korea (KRX): Samsung Electronics, SK Hynix, Naver, Kakao, Hyundai Motor

## Data sources and Apify Actor IDs
| Exchange | Source | Tool / Actor ID |
|---|---|---|
| Hong Kong | LIHKG forum | `claude_code_reviewer/lihkg-scraper` |
| Korea | Naver Finance discussion boards | `hgservices/naver-stock-discussion-scraper` |
| Both | Recent news | Exa (exa.com), `search_and_contents`, category "news" |
| Both | Prices | yfinance |

### About the second social source
The task asks for 2 social sources per exchange. I tried to add a second one
but could not find a working option:
- AAStocks Actor: the page was removed (Page not found).
- Daum Finance: no working discussion-board scraper exists on Apify. The only
  ones found read prices or news, and one was "Under maintenance".
- Telegram: the discover mode returned unrelated channels, and the one HK stock
  channel I found looked like an investment scam (promised 50% monthly profit),
  so I did not use it.

Exa news is used as the additional sentiment source for both exchanges.

## How to run
1. Install: `pip install yfinance pandas python-dotenv apify-client exa-py vaderSentiment scikit-learn plotly`
2. Create a `.env` file (never upload it):
```
APIFY_TOKEN=your_apify_token
EXA_API_KEY=your_exa_key
```
3. Run in this order:
```
python save_prices.py      # prices of all 10 stocks -> prices.csv
python collect_posts.py    # LIHKG and Naver posts -> hk_posts.csv, kr_posts.csv
python clean_posts.py      # keep last 10 days, UTC time
python collect_news.py     # Exa news -> news.csv
python score_sentiment.py  # sentiment scores
python add_weights.py      # engagement weights -> hk_weighted.csv, kr_weighted.csv
python build_summary.py    # one row per stock -> summary.csv
python detect_position.py  # position label per ticker -> positions.csv
python predict.py          # n+1 prediction and test -> predictions.csv
python make_report.py      # visual report -> report.html
```

## How it works
- **Time:** all timestamps are converted to UTC.
- **Hong Kong sentiment:** label given by the LIHKG Actor (positive, neutral, negative).
- **Korea sentiment:** simple Korean word list (positive and negative words).
- **News sentiment:** VADER.
- **Combined score:** 50% social + 50% news. Bullish above 0.15, Bearish below -0.15, else Neutral.
- **Support / resistance:** lowest low and highest high of the last 20 days.
- **Prediction:** Ridge regression on today's return and today's news sentiment.
  Walk-forward validation (train on the past only, then predict the next day).

## Results (honest)
- 110 out-of-sample predictions.
- Model average error: 1.967%. Naive baseline (tomorrow = today): 1.927%.
- Direction correct: 44.5%.
- **The model does not beat the naive baseline.** With about 20 days of prices
  and few posts, the signal is too weak. The predictions are for demonstration
  and are not trading advice.

## Limitations
- Only 9 Hong Kong LIHKG posts matched in the last 10 days.
- Naver boards are very busy: 468 of 500 posts were from one day. Collecting
  10 full days would need many more posts and more Apify credit.
- Korean word-list sentiment is basic, so many posts score zero.
- Only 1 social source per exchange (see above).

## Ideas for improvement
- Weight posts by likes, views and verified-holder badge.
- Use a multilingual sentiment model for Chinese and Korean text.
- Collect more days of data and test again.

## Added after the first version
- `add_weights.py`: every post gets a weight from its likes, dislikes, views
  (Korea) or likes and replies (Hong Kong). Verified holders count 1.5 times
  more. This changed the Hong Kong scores a lot (HSBC social score went from
  -0.333 to -0.115) and the Korean scores only a little, because most Korean
  posts have no likes.
- `detect_position.py`: counts words that show buying, holding or selling, and
  gives each ticker a position label (saved in `positions.csv`). Samsung shows
  "Mostly holding / buying". Tencent and Alibaba have no posts, so no label.
- HSBC, Xiaomi and Meituan have only 1 to 3 posts each, so their social
  scores are fragile and their Bullish or Neutral label comes mostly from news.