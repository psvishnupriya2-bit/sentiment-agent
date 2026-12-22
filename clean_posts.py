import pandas as pd

# ---------- Hong Kong ----------
hk = pd.read_csv("hk_posts.csv")
hk["created_at"] = pd.to_datetime(hk["crecollect_news.pyated_at"], utc=True)
cutoff = pd.Timestamp("2026-12-11", tz="UTC")
hk = hk[hk["created_at"] >= cutoff]
hk.to_csv("hk_clean.csv", index=False)
print("Hong Kong posts in last 10 days:", len(hk))

# ---------- Korea ----------
kr = pd.read_csv("kr_posts.csv")
kr["writtenAt"] = pd.to_datetime(kr["writtenAt"], utc=True)
kr.to_csv("kr_clean.csv", index=False)
print("Korea posts:", len(kr))
print(kr.groupby(kr["writtenAt"].dt.date).size())