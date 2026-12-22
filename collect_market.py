#!/usr/bin/env python3
"""AI Damag card-free collector — GitHub Actions (23 Dec 2026 v2).
Sirf public market data, koi key/personal data nahi.
BTC/ETH price (Binance Vision), top-20 breadth, funding + long/short + OI (OKX public)."""
import json, os, urllib.request
from datetime import datetime, timezone

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ai-damag-runner"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

out = {"generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "runner": "github-actions", "version": 2, "sources": {}}

COINS = ["BTC","ETH","SOL","XRP","DOGE","ADA","AVAX","LINK","SUI","NEAR",
         "LTC","DOT","UNI","AAVE","INJ","OP","ARB","ATOM","FIL","ETC"]

try:
    syms = ",".join('"%sUSDT"' % c for c in COINS)
    rows = get("https://data-api.binance.vision/api/v3/ticker/24hr?symbols=[%s]" % syms)
    coins = {}
    up = 0
    for t in rows:
        sym = t["symbol"].replace("USDT", "")
        chg = float(t["priceChangePercent"])
        coins[sym] = {"price": float(t["lastPrice"]), "change_24h_pct": chg}
        if chg > 0:
            up += 1
    out["coins"] = coins
    out["breadth_up_pct"] = round(100.0 * up / max(len(coins), 1), 1)
    if "BTC" in coins:
        out["btc_usdt"] = {"price": coins["BTC"]["price"],
                           "change_24h_pct": coins["BTC"]["change_24h_pct"]}
    out["sources"]["binance_vision"] = "ok"
except Exception as e:
    out["sources"]["binance_vision"] = "fail: %s" % type(e).__name__

for name, inst, key in [("btc", "BTC-USDT-SWAP", "btc_funding_rate"),
                        ("eth", "ETH-USDT-SWAP", "eth_funding_rate")]:
    try:
        f = get("https://www.okx.com/api/v5/public/funding-rate?instId=%s" % inst)
        out[key] = float(f["data"][0]["fundingRate"])
        out["sources"]["okx_funding_%s" % name] = "ok"
    except Exception as e:
        out["sources"]["okx_funding_%s" % name] = "fail: %s" % type(e).__name__

try:
    ls = get("https://www.okx.com/api/v5/rubik/stat/contracts/long-short-account-ratio?ccy=BTC&period=1H")
    out["btc_long_short_ratio"] = float(ls["data"][0][1])
    out["sources"]["okx_longshort"] = "ok"
except Exception as e:
    out["sources"]["okx_longshort"] = "fail: %s" % type(e).__name__

try:
    oi = get("https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP")
    out["btc_oi_contracts"] = float(oi["data"][0]["oi"])
    out["sources"]["okx_oi"] = "ok"
except Exception as e:
    out["sources"]["okx_oi"] = "fail: %s" % type(e).__name__

os.makedirs("data", exist_ok=True)
with open("data/market-test.json", "w") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out))
