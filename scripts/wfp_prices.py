"""Official WFP food prices for the four countries, saved where the pages can read them.

HDX redirects each file to a storage that only accepts its own website, so a browser cannot
download it from the DeltaX pages. The files are kept as published, with their origin and hash.
"""
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

API = "https://data.humdata.org/api/3/action/package_show?id=wfp-food-prices-for-"
COUNTRIES = {"El Salvador": ("el-salvador", "SLV"), "Perú": ("peru", "PER"),
             "República Dominicana": ("dominican-republic", "DOM"), "Panamá": ("panama", "PAN")}
COLUMNS = {"date", "market", "commodity", "unit", "currency", "pricetype", "priceflag", "price"}
OUT = Path(__file__).resolve().parents[1] / "docs" / "data" / "wfp"


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "wfp-prices/1"}), timeout=90) as response:
        return response.read()


def resource(package, slug):
    """The price file of a dataset; its list of markets is another file."""
    result = package.get("result") or {}
    if package.get("success") is not True or result.get("name") != "wfp-food-prices-for-" + slug:
        raise ValueError("Unexpected dataset for " + slug)
    found = [r for r in result["resources"] if str(r.get("format")).upper() == "CSV" and not r["name"].strip().lower().endswith("markets")]
    if len(found) != 1 or urlsplit(found[0]["url"]).scheme != "https" or urlsplit(found[0]["url"]).hostname != "data.humdata.org":
        raise ValueError("Expected one price file for " + slug)
    return result, found[0]


def check(raw, iso, published=None):
    """Rows and period of a file. A file that lost rows is not published."""
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    rows = [r for r in rows if not (r.get("date") or "").startswith("#")]
    if not rows or not COLUMNS <= set(rows[0]):
        raise ValueError("Unexpected columns for " + iso)
    if any(r.get("countryiso3", iso) != iso for r in rows):
        raise ValueError("Rows of another country for " + iso)
    if published and len(rows) < 0.95 * published["rows"]:
        raise ValueError(f"{iso} fell from {published['rows']} to {len(rows)} rows")
    dates = sorted(r["date"] for r in rows)
    return {"rows": len(rows), "first_date": dates[0], "last_date": dates[-1]}


def main(out=OUT, fetcher=fetch):
    index_path = out / "index.json"
    before = json.loads(index_path.read_text(encoding="utf-8"))["countries"] if index_path.exists() else {}
    files, countries = {}, {}
    for name, (slug, iso) in COUNTRIES.items():
        package, item = resource(json.loads(fetcher(API + slug)), slug)
        raw = fetcher(item["url"])
        countries[name] = {"file": iso.lower() + ".csv", "resource_id": item["id"], "name": item["name"], "dataset": package["title"],
                           "source_url": item["url"], "modified": item.get("last_modified"), "license": package.get("license_title"),
                           "sha256": hashlib.sha256(raw).hexdigest(), **check(raw, iso, before.get(name))}
        files[iso.lower() + ".csv"] = raw
    # Nothing is written until the four countries are correct, nor when nothing changed.
    if {n: c["sha256"] for n, c in countries.items()} != {n: c["sha256"] for n, c in before.items()}:
        out.mkdir(parents=True, exist_ok=True)
        for file, raw in files.items():
            (out / file).write_bytes(raw)
        index = {"schema": "deltax.wfp-food-prices/1", "source": "WFP / HDX", "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "countries": countries}
        index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, c in countries.items():
        print(name, c["rows"], "rows,", c["first_date"], "to", c["last_date"])


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"{type(error).__name__}: {error}")
