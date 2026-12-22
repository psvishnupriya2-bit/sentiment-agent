import numpy as np
import pandas as pd

hk = pd.read_csv("hk_scored.csv")
kr = pd.read_csv("kr_scored.csv")

# Weight = how important a post is (more likes and views = more weight)
hk["weight"] = (
    1
    + np.log1p(hk["like_count"].fillna(0))
    + np.log1p(hk["reply_count"].fillna(0))
)

kr["weight"] = (
    1
    + np.log1p(kr["likes"].fillna(0) + kr["dislikes"].fillna(0))
    + 0.5 * np.log1p(kr["views"].fillna(0))
)

# Verified stock holders count 1.5 times more
verified = kr["isHolderVerified"].astype(str) == "True"
kr.loc[verified, "weight"] = kr.loc[verified, "weight"] * 1.5

hk.to_csv("hk_weighted.csv", index=False)
kr.to_csv("kr_weighted.csv", index=False)

def compare(df):
    df = df.dropna(subset=["ticker"]).copy()
    df["ws"] = df["score"] * df["weight"]
    g = df.groupby("ticker")
    return pd.DataFrame({
        "posts": g.size(),
        "plain_avg": g["score"].mean().round(3),
        "weighted_avg": (g["ws"].sum() / g["weight"].sum()).round(3),
    })

print("HONG KONG")
print(compare(hk))
print()
print("KOREA")
print(compare(kr))
