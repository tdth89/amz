import sqlite3
import unittest
from pathlib import Path

class TestAsinMetrics(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((Path(__file__).resolve().parents[1] / "sql/asin_metrics.sql").read_text())
        self.db.executemany("INSERT INTO asin_daily VALUES (?,?,?,?,?,?,?,?,?)", [
            ("2026-01-01","US","DEMO1",10000,10,100,10,1000,5000),
            ("2026-01-02","US","DEMO1",20000,20,200,20,2000,20000),
            ("2026-01-01","US","DEMO2",0,0,0,0,0,0)])
    def test_weighted_ratios(self):
        self.assertEqual(self.db.execute("SELECT acos,tacos,roas FROM asin_period_totals WHERE asin='DEMO1'").fetchone(), (.12,.1,25000/3000))
    def test_undefined_ratio(self):
        self.assertEqual(self.db.execute("SELECT acos FROM asin_daily_kpi WHERE asin='DEMO2'").fetchone(), (None,))

if __name__ == "__main__":
    unittest.main()
