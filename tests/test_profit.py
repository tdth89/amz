import unittest
from decimal import Decimal as D

from decision_lab.profit import ad_cost, benchmark, capacity, compare, load


class ProfitTests(unittest.TestCase):
    def setUp(self):
        self.c = load()

    def test_flat_reference(self):
        for f, t, expected in [(.16, .15, ".14"), (.18, .175, ".095"), (.20, .20, ".05")]:
            self.assertEqual(benchmark(f, t), D(expected))

    def test_mixed_ads_replaces_tacos(self):
        self.assertEqual(ad_cost(40, dict(cpc=.9, cvr=.15, paid_share=.5)), 3)
        for bad in [dict(cpc=.6, cvr=0, paid_share=.4), dict(tacos=.2, cpc=.6),
                    dict(tacos=float("nan")), dict(tacos=2)]:
            with self.assertRaises(ValueError):
                ad_cost(40, bad)

    def test_carton_rotation_and_payload(self):
        self.assertEqual(capacity((12, 8, 4), (4, 12, 8), 10, 1), 1)
        self.assertEqual(capacity((12, 8, 4), (3, 2, 1), 10, 3), 3)

    def test_demo_and_reconciliation(self):
        report = compare(self.c)
        self.assertEqual(report["review_candidate"], "C")
        a, b, c, d = report["designs"]
        self.assertEqual(d["status"], "QA_NOT_PASSED")
        self.assertEqual([a["cartons"], b["cartons"], c["cartons"]], [84, 56, 63])
        self.assertEqual(c["operating_profit"], 2788)
        self.assertEqual(c["operating_profit"] - a["operating_profit"], 2104)
        self.assertEqual(c["max_tacos_for_target"], D(".1947"))
        for row in (a, b, c):
            costs = sum(row["costs_per_unit"].values()) * 1000
            self.assertEqual(report["monthly_revenue"] - costs - 2000, row["operating_profit"])

    def test_first_break_even_including_partial_carton(self):
        for row in compare(self.c)["designs"][:3]:
            for n in range(1, row["first_break_even_units"] + 1):
                paid = (n + row["units_per_carton"] - 1) // row["units_per_carton"]
                unit = 40 - sum(v for k, v in row["costs_per_unit"].items() if k != "ocean")
                self.assertEqual(unit * n - paid * 24 >= 2000, n == row["first_break_even_units"])

    def test_band_boundary_and_overflow(self):
        option = self.c["options"][2]
        option["lb"] = 2
        self.assertEqual(compare(self.c)["designs"][2]["costs_per_unit"]["fulfillment"], 6)
        option["lb"] = 6
        self.assertEqual(compare(self.c)["designs"][2]["status"], "NO_FEE_BAND")

    def test_no_candidate(self):
        for changes in [dict(max_payload_lb=.1), dict(fixed_monthly=5000),
                        dict(ads={"tacos": .6}), dict(target_margin=.30)]:
            self.assertIsNone(compare(dict(self.c, **changes))["review_candidate"])

    def test_invalid_input(self):
        for changes in [dict(monthly_orders=1.5), dict(outer_carton_inner_in=[1, 0, 4]),
                        dict(demo_fee_bands=[[2, 4], [1, 5]]), dict(options=[])]:
            with self.assertRaises(ValueError):
                compare(dict(self.c, **changes))
