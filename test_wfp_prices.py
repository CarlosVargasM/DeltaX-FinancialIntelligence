import json
import tempfile
import unittest
from pathlib import Path

from scripts import wfp_prices as w

HEADER = "date,market,commodity,unit,currency,pricetype,priceflag,price\n"


def answers(rows=3, name=None):
    def fetcher(url):
        if url.startswith(w.API):
            slug = url[len(w.API):]
            return json.dumps({"success": True, "result": {"name": name or "wfp-food-prices-for-" + slug, "title": slug, "resources": [
                {"id": slug, "name": "Food Prices", "format": "CSV", "url": "https://data.humdata.org/" + slug + ".csv"},
                {"id": "m", "name": "Peru - Markets", "format": "CSV", "url": "https://data.humdata.org/m.csv"}]}}).encode()
        return (HEADER + "".join(f"2026-01-{i + 1:02d},A,Maize,KG,USD,Retail,actual,{i}\n" for i in range(rows))).encode()
    return fetcher


class WfpPricesTest(unittest.TestCase):
    def test_files_are_kept_as_published_and_only_rewritten_when_they_change(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "wfp"
            w.main(out, answers())
            index = json.loads((out / "index.json").read_text(encoding="utf-8"))
            self.assertEqual({c["file"] for c in index["countries"].values()}, {"slv.csv", "per.csv", "dom.csv", "pan.csv"})
            self.assertEqual((index["countries"]["Perú"]["rows"], index["countries"]["Perú"]["last_date"]), (3, "2026-01-03"))
            self.assertEqual((out / "per.csv").read_bytes(), answers()("https://data.humdata.org/peru.csv"))
            stamp = (out / "index.json").stat().st_mtime_ns
            w.main(out, answers())
            self.assertEqual((out / "index.json").stat().st_mtime_ns, stamp)

    def test_a_shorter_file_or_another_dataset_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "wfp"
            w.main(out, answers(20))
            with self.assertRaisesRegex(ValueError, "fell from 20 to 3"):
                w.main(out, answers(3))
            with self.assertRaisesRegex(ValueError, "Unexpected dataset"):
                w.main(out, answers(20, "other"))
            self.assertEqual(json.loads((out / "index.json").read_text(encoding="utf-8"))["countries"]["Panamá"]["rows"], 20)

    def test_unknown_columns_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "columns"):
            w.check(b"a,b\n1,2\n", "SLV")


if __name__ == "__main__":
    unittest.main()
