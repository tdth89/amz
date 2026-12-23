"""Independent synthetic-data decision models. Advisory only; no API writes."""
from math import sqrt, isfinite, ceil


def nonnegative(*values):
    if any(not isfinite(v) or v < 0 for v in values):
        raise ValueError('Expected finite nonnegative values')


def wilson(successes, trials, z=1.96):
    nonnegative(successes, trials)
    if successes > trials or trials != int(trials) or successes != int(successes):
        raise ValueError('Invalid binomial counts')
    if not trials:
        return 0., 1.
    p = successes / trials
    d = 1 + z*z/trials
    c = (p + z*z/(2*trials))/d
    h = z*sqrt(p*(1-p)/trials + z*z/(4*trials*trials))/d
    return max(0., c-h), min(1., c+h)


def search_term(clicks, orders, spend, contribution, min_clicks=30):
    """Orders must count converted clicks, not units. No causal claim."""
    nonnegative(clicks, orders, spend, contribution, min_clicks)
    lo, hi = wilson(orders, clicks)
    if not clicks and spend:
        raise ValueError('Spend without clicks')
    cpc = spend/clicks if clicks else 0
    if clicks < min_clicks or not clicks:
        action = 'DISCOVERY'
    elif hi*contribution < cpc:
        action = 'REVIEW_PAUSE'
    elif lo*contribution > cpc:
        action = 'REVIEW_SCALE'
    else:
        action = 'COLLECT_OR_OPTIMIZE'
    return dict(action=action, cpc=cpc, cvr_interval=[lo,hi], approval_required=True)


def growth(total_sales, attributed_sales, spend):
    nonnegative(total_sales, attributed_sales, spend)
    if attributed_sales > total_sales:
        raise ValueError('Use aligned attribution scope and period')
    return dict(acos=spend/attributed_sales if attributed_sales else None,
                tacos=spend/total_sales if total_sales else None,
                unattributed_sales=total_sales-attributed_sales)


def economics(price, landed, fulfillment, referral_rate, marketing_rate, reserve_rate=0):
    nonnegative(price, landed, fulfillment, referral_rate, marketing_rate, reserve_rate)
    rates=referral_rate+marketing_rate+reserve_rate
    if not price or rates >= 1:
        raise ValueError('Invalid price or combined rates')
    pre=price*(1-referral_rate-reserve_rate)-landed-fulfillment
    return dict(contribution=pre-price*marketing_rate, break_even_acos=pre/price,
                break_even_price=(landed+fulfillment)/(1-rates))


def demand_plan(sessions, unit_session_rate, available):
    nonnegative(sessions, unit_session_rate, available)
    demand=sessions*unit_session_rate
    return dict(unconstrained_units=demand, sellable_units=min(demand,available), unmet_units=max(0,demand-available))


def replenish(daily_demand, lead_days, review_days, safety_units, on_hand, inbound):
    nonnegative(daily_demand, lead_days, review_days, safety_units, on_hand, inbound)
    target=ceil(daily_demand*(lead_days+review_days)+safety_units)
    return dict(target=target, order_units=max(0,ceil(target-on_hand-inbound)))


def cash_plan(opening_cash, periods):
    """Receipts are actual scheduled settlements, not booked sales."""
    nonnegative(opening_cash)
    cash=opening_cash; result=[]
    for p in periods:
        receipts=p['receipts']; outflows=p['outflows']; nonnegative(receipts,outflows)
        cash+=receipts-outflows
        result.append(cash)
    return dict(closing_balances=result, additional_funding=max(0,-min([opening_cash]+result)))


def allocate_budget(candidates, budget):
    """Greedy allocation of divisible test budgets; not a causal optimizer.
    Candidates must have passed stock and evidence gates upstream."""
    nonnegative(budget)
    result={}
    for c in candidates:
        nonnegative(c['cap'],c['score'])
        if c['id'] in result: raise ValueError('Duplicate ID')
        result[c['id']]=0
    for c in sorted(candidates,key=lambda x:(-x['score'],x['id'])):
        if c['eligible'] and c['score']>0:
            amount=min(budget,c['cap']); result[c['id']]=amount; budget-=amount
    return dict(allocations=result, unallocated=budget)
