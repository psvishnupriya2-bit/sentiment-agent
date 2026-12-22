import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

summary = pd.read_csv("summary.csv")
pred = pd.read_csv("predictions.csv")
res = pd.read_csv("walk_forward_results.csv")
prices = pd.read_csv("prices.csv", parse_dates=["Date"])

colors = {"Bullish": "#2e9e5b", "Bearish": "#d64545", "Neutral": "#8a8f98"}
model_err = res["model_err_%"].mean()
naive_err = res["naive_err_%"].mean()
dir_ok = res["direction_ok"].mean() * 100

pred = pred.merge(summary[["ticker", "name"]], on="ticker")

html = ["<html><head><meta charset='utf-8'><title>Sentiment Report</title>",
        "<style>body{font-family:Arial;max-width:1100px;margin:30px auto;padding:0 15px;}",
        "table{border-collapse:collapse;width:100%;margin:10px 0 25px;}",
        "th,td{border:1px solid #ccc;padding:6px 10px;text-align:right;}",
        "th{background:#f0f0f0;} td:nth-child(1),td:nth-child(2){text-align:left;}",
        ".box{background:#fff8e1;border:1px solid #e6c200;padding:12px;margin:15px 0;}</style></head><body>"]
html.append("<h1>Social Sentiment Report: HKEX and KRX</h1>")
html.append("<p>Report date: 2026-12-21. Sources: LIHKG (Hong Kong), Naver Finance boards (Korea), Exa news (both).</p>")

for ex, title in [("HKEX", "Hong Kong (HKEX)"), ("KRX", "Korea (KRX)")]:
    d = summary[summary.exchange == ex].sort_values(
        ["social_mentions", "combined_score"], ascending=[False, False])
    html.append("<h2>" + title + "</h2>")

    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Social mentions", "Combined sentiment score"))
    fig.add_trace(go.Bar(x=d["name"], y=d["social_mentions"],
                         marker_color=[colors[x] for x in d["direction"]]), row=1, col=1)
    fig.add_trace(go.Bar(x=d["name"], y=d["combined_score"],
                         marker_color=[colors[x] for x in d["direction"]]), row=1, col=2)
    fig.update_layout(showlegend=False, height=350, margin=dict(t=40, b=40))
    html.append(fig.to_html(full_html=False, include_plotlyjs="cdn"))

    cols = ["name", "ticker", "current_price", "social_mentions", "news_articles",
            "social_score", "news_score", "combined_score", "direction", "support", "resistance"]
    html.append(d[cols].to_html(index=False, border=0))

    # price charts with support and resistance
    sub = make_subplots(rows=2, cols=3, subplot_titles=list(d["name"]))
    for i, (_, r) in enumerate(d.iterrows()):
        p = prices[prices["ticker"] == r["ticker"]]
        row, col = i // 3 + 1, i % 3 + 1
        sub.add_trace(go.Scatter(x=p["Date"], y=p["Close"], mode="lines"), row=row, col=col)
        sub.add_hline(y=r["support"], line_dash="dot", line_color="green", row=row, col=col)
        sub.add_hline(y=r["resistance"], line_dash="dot", line_color="red", row=row, col=col)
    sub.update_layout(showlegend=False, height=500, margin=dict(t=40, b=30))
    html.append("<p>Price (line), support (green dotted), resistance (red dotted)</p>")
    html.append(sub.to_html(full_html=False, include_plotlyjs=False))

html.append("<h2>Prediction for the next trading day (n+1)</h2>")
html.append(pred[["name", "ticker", "Close", "predicted_next_close",
                  "predicted_direction"]].to_html(index=False, border=0))

html.append("<h2>How good is the prediction?</h2>")
html.append("<div class='box'>")
html.append("<p>Walk-forward test on " + str(len(res)) + " predictions (train on the past only).</p>")
html.append("<ul><li>Our model average error: <b>" + str(round(model_err, 3)) + "%</b></li>")
html.append("<li>Naive baseline (tomorrow = today): <b>" + str(round(naive_err, 3)) + "%</b></li>")
html.append("<li>Direction correct: <b>" + str(round(dir_ok, 1)) + "%</b></li></ul>")
html.append("<p><b>Conclusion:</b> the model does not beat the naive baseline. With only about 20 days of "
            "prices and a small number of posts, the signal is too weak. These predictions are for "
            "demonstration and should not be used for trading.</p></div>")

html.append("<h2>Limitations</h2><ul>")
html.append("<li>Hong Kong had very few LIHKG posts in the last 10 days.</li>")
html.append("<li>Korean posts came mostly from today because Naver boards are very busy.</li>")
html.append("<li>Korean sentiment uses a simple word list, so many posts score zero.</li>")
html.append("<li>Support and resistance are the lowest and highest prices of the last 20 days.</li></ul>")
html.append("</body></html>")

with open("report.html", "w", encoding="utf-8") as f:
    f.write("\n".join(html))
print("Saved report.html")