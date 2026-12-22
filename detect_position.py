import pandas as pd

# Words that show what the poster is doing (Korean and Cantonese/Chinese)
BUY = ["매수", "풀매수", "존버", "물렸", "물타기", "買入", "入貨", "持有", "加倉"]
SELL = ["매도", "손절", "익절", "투매", "沽", "割肉", "止蝕", "清倉", "減倉"]

hk = pd.read_csv("hk_weighted.csv")
kr = pd.read_csv("kr_weighted.csv")

hk["text_all"] = hk["title"].fillna("") + " " + hk["content"].fillna("")
kr["text_all"] = kr["title"].fillna("") + " " + kr["text"].fillna("")

posts = pd.concat([hk[["ticker", "text_all"]], kr[["ticker", "text_all"]]])
posts = posts.dropna(subset=["ticker"])

def count_words(text, words):
    return sum(text.count(w) for w in words)

posts["buy_hits"] = posts["text_all"].apply(lambda t: count_words(t, BUY))
posts["sell_hits"] = posts["text_all"].apply(lambda t: count_words(t, SELL))

g = posts.groupby("ticker")[["buy_hits", "sell_hits"]].sum()
g["posts_with_position"] = posts[(posts["buy_hits"] > 0) | (posts["sell_hits"] > 0)].groupby("ticker").size()
g["posts_with_position"] = g["posts_with_position"].fillna(0).astype(int)

def label(row):
    if row["buy_hits"] + row["sell_hits"] == 0:
        return "No position talk"
    if row["buy_hits"] > 1.5 * row["sell_hits"]:
        return "Mostly holding / buying"
    if row["sell_hits"] > 1.5 * row["buy_hits"]:
        return "Mostly selling"
    return "Mixed"

g["position"] = g.apply(label, axis=1)
g.to_csv("positions.csv")
print(g)