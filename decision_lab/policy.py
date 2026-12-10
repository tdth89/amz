"""Deterministic, advisory-only PPC policy. No external integrations."""
import csv
import json
import math
import sys

FIELDS = ('price', 'landed_cost', 'referral_fee', 'fulfillment_fee', 'return_allowance', 'cpc', 'cvr', 'stock', 'daily_demand', 'lead_time_days')


def recommend(row, buffer_days=7):
    sku = str(row.get('sku', '')).strip()
    result = {'sku': sku, 'policy_version': '0.1.0', 'approval_required': True}
    try:
        x = {k: float(row[k]) for k in FIELDS}
        if not sku or any(not math.isfinite(v) or v < 0 for v in x.values()):
            raise ValueError('invalid or missing values')
        if x['price'] <= 0 or not 0 < x['cvr'] <= 1 or x['daily_demand'] <= 0 or not math.isfinite(buffer_days) or buffer_days < 0:
            raise ValueError('invalid price, CVR, demand or buffer')
    except (KeyError, ValueError, TypeError, OverflowError):
        return {**result, 'action': 'REVIEW_DATA', 'reason': 'Missing or invalid essential inputs'}
    pre = x['price'] - sum(x[k] for k in ('landed_cost', 'referral_fee', 'fulfillment_fee', 'return_allowance'))
    ad_cost = x['cpc'] / x['cvr']
    contribution = pre - ad_cost
    coverage = x['stock'] / x['daily_demand']
    metrics = (pre, ad_cost, contribution, coverage, pre / x['price'], pre * x['cvr'])
    if not all(math.isfinite(v) for v in metrics):
        return {**result, 'action': 'REVIEW_DATA', 'reason': 'Nonfinite calculated metric'}
    result.update(inputs=x, stock_coverage_days=round(coverage, 2), pre_ad_contribution=round(pre, 2),
                  break_even_acos=round(pre / x['price'], 4) if pre > 0 else None,
                  break_even_cpc=round(pre * x['cvr'], 4) if pre > 0 else None,
                  expected_ad_order_contribution=round(contribution, 2))
    if x['stock'] == 0 or coverage <= x['lead_time_days'] + buffer_days:
        action, reason = 'HOLD_SCALE', 'Stock coverage insufficient for replenishment lead time plus buffer'
    elif pre <= 0 or contribution <= 0:
        action, reason = 'REVIEW_ECONOMICS', 'No positive expected contribution after advertising'
    else:
        action, reason = 'REVIEW_LIMITED_TEST', 'Stock and unit-economics gates pass; validate incrementality and budget'
    return {**result, 'action': action, 'reason': reason}


def main(path):
    with open(path, newline='', encoding='utf-8') as handle:
        for row in csv.DictReader(handle):
            print(json.dumps(recommend(row), allow_nan=False, sort_keys=True))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python -m decision_lab.policy <csv>')
    main(sys.argv[1])
