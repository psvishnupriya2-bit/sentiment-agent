import os
import pandas as pd
from dotenv import load_dotenv
from apify_client import ApifyClient

load_dotenv()
client = ApifyClient(os.getenv("APIFY_TOKEN"))

# ---------- Hong Kong: LIHKG ----------
# Tencent, Alibaba, HSBC, Meituan, Xiaomi (in Chinese)
hk_input = {
    "mode": "search",
    "keywords": ["騰訊", "阿里巴巴", "滙豐", "美團", "小米"],
    "maxItems": 40,
    "order": "desc_create_time",
    "dateFrom": "10d",
    "aiLabels": True,
    "proxyConfiguration": {"useApifyProxy": True},
}
run = client.actor("claude_code_reviewer/lihkg-scraper").call(run_input=hk_input)
hk_posts = list(client.dataset(run.default_dataset_id).iterate_items())
pd.DataFrame(hk_posts).to_csv("hk_posts.csv", index=False)
print("Hong Kong posts saved:", len(hk_posts))

# ---------- Korea: Naver ----------
# Samsung, SK Hynix, Naver, Kakao, Hyundai Motor
kr_input = {
    "stocks": ["005930", "000660", "035420", "035720", "005380"],
    "dateFrom": "2026-12-11",
    "maxResults": 100,
}
run = client.actor("hgservices/naver-stock-discussion-scraper").call(run_input=kr_input)
kr_posts = list(client.dataset(run.default_dataset_id).iterate_items())
pd.DataFrame(kr_posts).to_csv("kr_posts.csv", index=False)
print("Korea posts saved:", len(kr_posts))
