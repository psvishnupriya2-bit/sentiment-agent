import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# ---------- Hong Kong: use the scraper's label ----------
hk = pd.read_csv("hk_clean.csv")
label_to_score = {"positive": 1, "neutral": 0, "negative": -1}
hk["score"] = hk["ai_sentiment_label"].map(label_to_score).fillna(0)

# find which stock each post is about, using Chinese names
hk_names = {
    "0700.HK": ["騰訊", "腾讯"],
    "9988.HK": ["阿里"],
    "0005.HK": ["滙豐", "汇丰"],
    "3690.HK": ["美團", "美团"],
    "1810.HK": ["小米"],
}

def find_ticker(text):
    for ticker, words in hk_names.items():
        for w in words:
            if w in str(text):
                return ticker
    return None

hk["ticker"] = (hk["title"].fillna("") + " " + hk["content"].fillna("")).apply(find_ticker)
hk.to_csv("hk_scored.csv", index=False)

# ---------- Korea: simple word list ----------
POSITIVE = ["상승", "매수", "호재", "급등", "반등", "강세", "신고가", "돌파", "대박", "오른다"]
NEGATIVE = ["하락", "매도", "손절", "악재", "급락", "폭락", "약세", "손해", "투매", "물렸"]

def korean_score(text):
    text = str(text)
    p = sum(text.count(w) for w in POSITIVE)
    n = sum(text.count(w) for w in NEGATIVE)
    if p + n == 0:
        return 0
    return (p - n) / (p + n)

kr = pd.read_csv("kr_clean.csv")
kr["score"] = (kr["title"].fillna("") + " " + kr["text"].fillna("")).apply(korean_score)
kr["ticker"] = kr["stockCode"].astype(str).str.zfill(6) + ".KS"
kr.to_csv("kr_scored.csv", index=False)

# ---------- News: VADER ----------
analyzer = SentimentIntensityAnalyzer()
news = pd.read_csv("news.csv")
news["score"] = (news["title"].fillna("") + ". " + news["text"].fillna("")).apply(
    lambda t: analyzer.polarity_scores(t)["compound"]
)
news.to_csv("news_scored.csv", index=False)

# ---------- Summary ----------
print("HONG KONG posts per ticker:")
print(hk.groupby("ticker")["score"].agg(["count", "mean"]))
print()
print("KOREA posts per ticker:")
print(kr.groupby("ticker")["score"].agg(["count", "mean"]))
print()
print("NEWS per ticker:")
print(news.groupby("ticker")["score"].agg(["count", "mean"]))