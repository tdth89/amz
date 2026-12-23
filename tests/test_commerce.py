import unittest
from decision_lab.commerce import *

class CommerceTests(unittest.TestCase):
    def test_discovery(self): self.assertEqual(search_term(5,0,3,8)['action'],'DISCOVERY')
    def test_pause(self): self.assertEqual(search_term(100,0,100,8)['action'],'REVIEW_PAUSE')
    def test_scale(self): self.assertEqual(search_term(100,30,20,8)['action'],'REVIEW_SCALE')
    def test_invalid_counts(self):
        with self.assertRaises(ValueError): search_term(3,4,2,8)
    def test_growth(self): self.assertAlmostEqual(growth(1000,400,100)['tacos'],.1)
    def test_zero(self): self.assertIsNone(growth(0,0,0)['acos'])
    def test_price(self): self.assertAlmostEqual(economics(20,5,4,.15,.1)['contribution'],6)
    def test_referral_updates(self): self.assertAlmostEqual(economics(22,5,4,.15,.1)['contribution'],7.5)
    def test_demand(self): self.assertEqual(demand_plan(1000,.1,80)['unmet_units'],20)
    def test_replenish(self): self.assertEqual(replenish(10,20,5,30,100,50)['order_units'],130)
    def test_cash(self): self.assertEqual(cash_plan(100,[dict(receipts=0,outflows=150),dict(receipts=200,outflows=0)])['additional_funding'],50)
    def test_allocation(self): self.assertEqual(allocate_budget([dict(id='A',cap=80,score=2,eligible=True),dict(id='B',cap=80,score=1,eligible=True)],100)['allocations'],{'A':80,'B':20})
    def test_guard(self): self.assertEqual(allocate_budget([dict(id='A',cap=80,score=2,eligible=False)],100)['unallocated'],100)
