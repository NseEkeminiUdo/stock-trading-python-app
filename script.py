import requests
import os
import csv
import string
import time
from dotenv import load_dotenv

load_dotenv()

POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

BASE_URL = "https://api.polygon.io/v3/reference/tickers"
LIMIT = 1000
SLEEP_SECONDS = 15  # safe for free tier

example_ticker = {
    'ticker': 'IXG',
    'name': 'iShares Global Financials ETF',
    'market': 'stocks',
    'locale': 'us',
    'primary_exchange': 'ARCX',
    'type': 'ETF',
    'active': True,
    'currency_name': 'usd',
    'cik': '0001100663',
    'composite_figi': 'BBG000L77B26',
    'share_class_figi': 'BBG001SJX8P4',
    'last_updated_utc': '2025-12-16T07:06:34.862266582Z'
}

FIELDNAMES = example_ticker.keys()
OUTPUT_CSV = "tickers.csv"


def fetch_tickers_by_prefix(prefix: str):
    """Fetch all tickers starting with a given prefix."""
    tickers = []

    params = {
        "market": "stocks",
        "active": "true",
        "order": "asc",
        "sort": "ticker",
        "limit": LIMIT,
        "ticker.gte": prefix,
        "apiKey": POLYGON_API_KEY
    }
    
    if prefix != "Z":
        params["ticker.lt"] = chr(ord(prefix) + 1)
    
    url = BASE_URL

    while url:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        tickers.extend(data.get("results", []))
        url = data.get("next_url")

        # params only needed on first request
        params = None

    return tickers


def write_to_csv(tickers):
    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        for t in tickers:
            writer.writerow({k: t.get(k, "") for k in FIELDNAMES})


# ---- MAIN SCRIPT ----

# Write header once
with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
    writer.writeheader()

total_count = 0

for prefix in string.ascii_uppercase:
    print(f"Fetching tickers starting with '{prefix}'")

    batch = fetch_tickers_by_prefix(prefix)
    write_to_csv(batch)

    total_count += len(batch)
    print(f"  → {len(batch)} tickers")

    # sleep BETWEEN independent queries
    time.sleep(SLEEP_SECONDS)

print(f"\n✅ Done. Total tickers fetched: {total_count}")
