import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge

prices = pd.read_csv("prices.csv", parse_dates=["Date"])
news = pd.read_csv("news_scored.csv")

# daily news sentiment per stock
news["date"] = pd.to_datetime(news["published"], utc=True, errors="coerce")
news["date"] = news["date"].dt.tz_localize(None).dt.normalize()
daily = news.groupby(["ticker", "date"])["score"].mean().reset_index()
daily = daily.rename(columns={"score": "news_score"})

df = prices.sort_values(["ticker", "Date"]).copy()
df["Date"] = df["Date"].dt.normalize()
df = df.merge(daily, left_on=["ticker", "Date"], right_on=["ticker", "date"], how="left")
df["news_score"] = df["news_score"].fillna(0)

# features: today's return and today's news sentiment
df["ret"] = df.groupby("ticker")["Close"].pct_change()
df["next_close"] = df.groupby("ticker")["Close"].shift(-1)
df["next_ret"] = df["next_close"] / df["Close"] - 1
df = df.dropna(subset=["ret"])

features = ["ret", "news_score"]

# ---------- Walk-forward test ----------
# Train only on the past, then predict the next day. Never look ahead.
dates = sorted(df["Date"].unique())
results = []
for d in dates[8:]:
    train = df[(df["Date"] < d) & df["next_ret"].notna()]
    test = df[(df["Date"] == d) & df["next_ret"].notna()]
    if len(train) < 20 or len(test) == 0:
        continue
    model = Ridge(alpha=1.0).fit(train[features], train["next_ret"])
    pred_ret = model.predict(test[features])
    out = test[["ticker", "Date", "Close", "next_close", "next_ret"]].copy()
    out["pred_ret"] = pred_ret
    results.append(out)

res = pd.concat(results)
res["pred_price"] = res["Close"] * (1 + res["pred_ret"])
res["naive_price"] = res["Close"]

res["model_err_%"] = (res["pred_price"] - res["next_close"]).abs() / res["next_close"] * 100
res["naive_err_%"] = (res["naive_price"] - res["next_close"]).abs() / res["next_close"] * 100
res["direction_ok"] = np.sign(res["pred_ret"]) == np.sign(res["next_ret"])

print("Number of test predictions:", len(res))
print("Average error, our model :", round(res["model_err_%"].mean(), 3), "%")
print("Average error, naive     :", round(res["naive_err_%"].mean(), 3), "%")
print("Direction correct        :", round(res["direction_ok"].mean() * 100, 1), "%")
res.to_csv("walk_forward_results.csv", index=False)

# ---------- Predict tomorrow (n+1) ----------
train_all = df[df["next_ret"].notna()]
model = Ridge(alpha=1.0).fit(train_all[features], train_all["next_ret"])
last = df[df["Date"] == df.groupby("ticker")["Date"].transform("max")].copy()
last["pred_ret"] = model.predict(last[features])
last["predicted_next_close"] = (last["Close"] * (1 + last["pred_ret"])).round(2)
last["predicted_direction"] = np.where(last["pred_ret"] > 0, "Up", "Down")
tomorrow = last[["ticker", "Date", "Close", "predicted_next_close", "predicted_direction"]]
tomorrow.to_csv("predictions.csv", index=False)
print()
print(tomorrow.to_string(index=False))