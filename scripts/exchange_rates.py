"""Official exchange rates (national currency per US dollar, period average) from the IMF Exchange Rates dataset.

One request per frequency covers every country. Rates are expressed in the current national currency.
  python scripts/exchange_rates.py            updates docs/data/official-exchange-rates.json
"""
import json
import math
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/ER/+/*.XDC_USD.PA_RT."
OUTPUT = Path(__file__).parents[1] / "docs/data/official-exchange-rates.json"
# Countries of the agricultural modules, with their current currency; the others keep annual rates only.
CURRENCIES = {"BOL": "BOB", "BRA": "BRL", "CHL": "CLP", "COL": "COP", "CRI": "CRC", "DOM": "DOP", "ECU": "USD", "SLV": "USD",
              "GTM": "GTQ", "HTI": "HTG", "HND": "HNL", "MEX": "MXN", "NIC": "NIO", "PAN": "PAB", "PER": "PEN", "BLZ": "BZD",
              "CUB": "CUP", "JAM": "JMD", "USA": "USD", "PRI": "USD", "TTO": "TTD"}


def fetch(frequency):
    request = urllib.request.Request(API + frequency, headers={"User-Agent": "Mozilla/5.0 (compatible; exchange-rate reader)"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def read(document):
    """{country: {period: rate}} with positive finite values; monthly periods as YYYY-MM."""
    structure = document["data"]["structures"][0]["dimensions"]
    countries = [v["id"] for v in structure["series"][0]["values"]]
    periods = [v["value"].replace("-M", "-") for v in structure["observation"][0]["values"]]
    result = {}
    for key, series in document["data"]["dataSets"][0]["series"].items():
        rates = {}
        for position, observation in series["observations"].items():
            value = float(observation[0]) if observation[0] not in (None, "") else math.nan
            if math.isfinite(value) and value > 0:
                rates[periods[int(position)]] = float(f"{value:.8g}")
        if rates:
            result[countries[int(key.split(":")[0])]] = dict(sorted(rates.items()))
    return result


def build(annual, monthly, now=None):
    rates = {code: {"A": series} for code, series in sorted(annual.items())}
    for code, currency in CURRENCIES.items():
        entry = rates.setdefault(code, {"A": {}})
        entry["currency"] = currency
        entry["M"] = monthly.get(code, {})
    rates["PRI"]["identity"] = "USD"  # Puerto Rico uses the US dollar; the IMF does not publish a series.
    missing = [c for c in CURRENCIES if not rates[c]["M"] and "identity" not in rates[c]]
    if missing:
        raise ValueError("The IMF returned no monthly rates for " + ", ".join(missing))
    return {"source": API, "publisher": "International Monetary Fund, Exchange Rates (ER)", "unit": "national currency per US dollar, period average",
            "basis": "current national currency", "retrieved_at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"), "rates": rates}


def main():
    result = build(read(fetch("A")), read(fetch("M")))
    old = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    if old.get("rates") == result["rates"]:
        print("No changes")
        return
    OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(result["rates"]), "countries;", {c: max(result["rates"][c]["M"], default=None) for c in CURRENCIES})


if __name__ == "__main__":
    main()
