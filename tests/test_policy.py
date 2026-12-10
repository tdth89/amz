import unittest
from decision_lab.policy import recommend

BASE = dict(sku='SYN-A', price=20, landed_cost=5, referral_fee=3, fulfillment_fee=4, return_allowance=1, cpc=.5, cvr=.1, stock=400, daily_demand=5, lead_time_days=30)


class PolicyTest(unittest.TestCase):
    def test_positive_contribution(self):
        r = recommend(BASE)
        self.assertEqual(r['action'], 'REVIEW_LIMITED_TEST')
        self.assertEqual(r['expected_ad_order_contribution'], 2)
        self.assertEqual(r['break_even_acos'], .35)
        self.assertTrue(r['approval_required'])

    def test_stock_constraint(self):
        self.assertEqual(recommend(dict(BASE, stock=185))['action'], 'HOLD_SCALE')
        self.assertEqual(recommend(dict(BASE, stock=0))['action'], 'HOLD_SCALE')

    def test_negative_contribution(self):
        self.assertEqual(recommend(dict(BASE, cvr=.05))['action'], 'REVIEW_ECONOMICS')

    def test_missing_invalid_inputs(self):
        for change in ({'cvr': ''}, {'cvr': 0}, {'cvr': 2}, {'cpc': float('nan')}, {'stock': -1}, {'daily_demand': 0}, {'price': 0}):
            with self.subTest(change=change):
                self.assertEqual(recommend(dict(BASE, **change))['action'], 'REVIEW_DATA')

    def test_nonpositive_pre_ad(self):
        r = recommend(dict(BASE, landed_cost=20))
        self.assertEqual(r['action'], 'REVIEW_ECONOMICS')
        self.assertIsNone(r['break_even_acos'])

    def test_no_sku(self):
        self.assertEqual(recommend(dict(BASE, sku=''))['action'], 'REVIEW_DATA')
