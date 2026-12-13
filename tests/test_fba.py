import json
import unittest
from decimal import Decimal as D

from decision_lab.fba import CARD, quote
from decision_lab.profit import DEMO, load, compare


class PeakFees(unittest.TestCase):
    def test_price_breaks(self):
        for price, fee in [(9.99, "3.26"), (10, "4.11"), (50, "4.11"), (50.01, "4.38")]:
            self.assertEqual(quote(price, [3, 3, 2], D(".2"))["fee"], D(fee))

    def test_size_and_weight(self):
        self.assertEqual(quote(30, [12, D(".75"), 15], 1)["tier"], "Small standard")
        self.assertEqual(quote(30, [4, 2, 3], D("1.75"))["fee"], D("6.10"))
        self.assertEqual(quote(30, [4, 2, 3], D("1.751"))["fee"], D("6.37"))
        self.assertEqual(quote(30, [4, 2, 3], D("3.01"))["base"], D("7.59"))
        self.assertEqual(quote(30, [4, 2, 3], 20)["base"], D("12.95"))

    def test_bulky(self):
        self.assertEqual(quote(30, [1, 20, 1], 1)["tier"], "Small bulky")
        self.assertEqual(quote(30, [1, 40, 10], 1)["base"], D("12.29"))
        self.assertIsNone(quote(30, [60, 10, 1], 1))

    def test_case(self):
        report = compare(load(DEMO.with_name("packaging_peak.json")))
        self.assertEqual(report["review_candidate"], "B")
        self.assertEqual([r["operating_profit"] for r in report["designs"][:3]],
                         [454, 2256, 2218])

    def test_case_07_carton_and_fee_thresholds(self):
        config = load(DEMO.with_name("packaging_peak.json"))
        pack = next(p for p in config["options"] if p["id"] == "C")
        for weight, capacity, cartons, fee, profit in [
            ("1.80", 16, 63, "6.37", 2218),
            ("1.76", 17, 59, "6.37", 2314),
            ("1.75", 17, 59, "6.10", 2584),
        ]:
            with self.subTest(weight=weight):
                pack["lb"] = D(weight)
                rows = {r["id"]: r for r in compare(config)["designs"]}
                c = rows["C"]
                self.assertEqual((c["units_per_carton"], c["cartons"]), (capacity, cartons))
                self.assertEqual(c["fulfillment_quote"]["fee"], D(fee))
                self.assertEqual(c["operating_profit"], profit)
                self.assertEqual(rows["B"]["operating_profit"], 2256)

    def test_embedded_card(self):
        html = (DEMO.parents[1] / "fba.html").read_text(encoding="utf8")
        data = html.split("const card=")[1].split(";")[0]
        self.assertEqual(json.loads(data, parse_float=D), CARD)
