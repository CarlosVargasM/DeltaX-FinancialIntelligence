import unittest

from scripts.exchange_rates import CURRENCIES, build, read


def document(series):
    periods = ["2025-M01", "2025-M02"]
    return {"data": {"structures": [{"dimensions": {"series": [{"values": [{"id": c} for c in series]}], "observation": [{"values": [{"value": p} for p in periods]}]}}],
                     "dataSets": [{"series": {f"{i}:0:0:0": {"observations": {str(j): [v] for j, v in enumerate(values)}} for i, values in enumerate(series.values())}}]}}


class ExchangeRateTests(unittest.TestCase):
    def test_only_positive_finite_values_are_kept(self):
        self.assertEqual(read(document({"PER": ["3.7", None], "CHL": ["0", "nan"]})), {"PER": {"2025-01": 3.7}})

    def test_missing_priority_country_stops_the_update(self):
        monthly = {c: {"2025-01": 1.0} for c in CURRENCIES if c not in ("PRI", "PER")}
        with self.assertRaisesRegex(ValueError, "PER"):
            build({}, monthly)
        rates = build({"FRA": {"2025": 0.9}}, monthly | {"PER": {"2025-01": 3.7}})["rates"]
        self.assertEqual(rates["PER"], {"A": {}, "currency": "PEN", "M": {"2025-01": 3.7}})
        self.assertEqual(rates["FRA"], {"A": {"2025": 0.9}})


if __name__ == "__main__":
    unittest.main()
