#!/usr/bin/env python3
"""Halka market-data collector — GitHub Actions test (22 Dec 2026).
Sirf public market data, koi key/personal data nahi.
BTC price (Binance Vision spot), funding + long/short ratio (OKX public)."""
import json, os, urllib.request
from datetime import datetime, timezone

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ai-damag-runner-test"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

out = {"generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "runner": "github-actions-test", "sources": {}}

try:
    t = get("https://data-api.binance.vision/api/v3/ticker/24hr?symbol=BTCUSDT")
    out["btc_usdt"] = {"price": float(t["lastPrice"]),
                       "change_24h_pct": float(t["priceChangePercent"]),
                       "volume_24h_btc": float(t["volume"])}
    out["sources"]["binance_vision"] = "ok"
except Exception as e:
    out["sources"]["binance_vision"] = f"fail: {type(e).__name__}"

try:
    f = get("https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP")
    out["btc_funding_rate"] = float(f["data"][0]["fundingRate"])
    out["sources"]["okx_funding"] = "ok"
except Exception as e:
    out["sources"]["okx_funding"] = f"fail: {type(e).__name__}"

try:
    ls = get("https://www.okx.com/api/v5/rubik/stat/contracts/long-short-account-ratio?ccy=BTC&period=1H")
    out["btc_long_short_ratio"] = float(ls["data"][0][1])
    out["sources"]["okx_longshort"] = "ok"
except Exception as e:
    out["sources"]["okx_longshort"] = f"fail: {type(e).__name__}"

os.makedirs("data", exist_ok=True)
with open("data/market-test.json", "w") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out))
