#!/usr/bin/env python3
"""Pull live Bitcoin Frogs stats from Satflow's public collection page and write data/live.json."""
import json, re, sys, time, urllib.request, datetime

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}

def get(url, timeout=30):
    for t in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode("utf-8", "replace")
        except Exception as e:
            err = e; time.sleep(2 + t * 3)
    raise err

def num(s, key):
    m = re.search(r'"%s"\s*:\s*"?(-?[0-9.]+)' % re.escape(key), s)
    return float(m.group(1)) if m else None

def btc_usd():
    for url, path in [("https://api.coinbase.com/v2/prices/BTC-USD/spot", ("data", "amount")),
                      ("https://api.kraken.com/0/public/Ticker?pair=XBTUSD", None)]:
        try:
            j = json.loads(get(url, 15))
            if path: return round(float(j[path[0]][path[1]]))
            return round(float(list(j["result"].values())[0]["c"][0]))
        except Exception:
            pass
    return None

def main():
    html = get("https://www.satflow.com/ordinals/bitcoin-frogs").replace('\\"', '"')
    out = {
        "floor": num(html, "floorPrice"),
        "listed": num(html, "listedItems"),
        "volume1d": num(html, "volume1D"),
        "volume7d": num(html, "volume7D"),
        "sales7d": num(html, "sales7d"),
        "change1d": num(html, "floor1DChangePercent"),
        "change7d": num(html, "floor7DChangePercent"),
        "supply": 10000,
        "btcUsd": btc_usd(),
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "https://www.satflow.com/ordinals/bitcoin-frogs",
    }
    if out["floor"] is None or out["listed"] is None:
        print("Satflow page shape changed, keeping old data", file=sys.stderr); sys.exit(1)
    out["listed"] = int(out["listed"])
    if out["sales7d"] is not None: out["sales7d"] = int(out["sales7d"])
    json.dump(out, open("data/live.json", "w"), indent=1)
    print(json.dumps(out))

if __name__ == "__main__":
    main()
