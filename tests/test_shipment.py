import unittest
from decision_lab.shipment import plans, freight


class ShipmentTest(unittest.TestCase):
    def test_base(self):
        rows = sorted(plans(), key=lambda r: -r["profit_month"])
        self.assertEqual(len(rows), 450)
        self.assertEqual({r["design"] for r in rows}, {"A", "B", "C"})
        self.assertEqual([rows[0][k] for k in ("design", "days", "cartons", "profit_month")],
                         ["C", 51, 1063, 50714.12])
        self.assertEqual(rows[1]["profit_month"], 50684.10)
        best_b = next(row for row in rows if row["design"] == "B")
        self.assertEqual(best_b["profit_month"], 49297.10)
        self.assertEqual(rows[0]["cbm"], 59.855)
        self.assertEqual(rows[1]["days"], 50)

    def test_storage(self):
        self.assertEqual(max(r["days"] for r in plans(limit=20000)), 45)
        self.assertFalse(list(plans(limit=5000)))
        with self.assertRaises(ValueError):
            list(plans(monthly=0))

    def test_modes(self):
        self.assertEqual(freight(61, 1, 100, 150, 6000), (6350, "FCL+LCL"))
        self.assertEqual(freight(1, .05, 10, 150, 6000), (150, "LCL"))
