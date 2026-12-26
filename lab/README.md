# Inventory and advertising decisions

[Open the interactive demo](https://tdth89.github.io/amz/lab/) · [Inventory model](bridge.py) · [Matched experiment](ppc.py)

Synthetic examples in USD. The page runs locally without credentials or external scripts. The two examples have separate populations. No orders or bids are submitted.

## Reproduce from repository root

Use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r lab/requirements.txt
python -m pytest -q lab/tests
python -m lab.bridge
python -m lab.ppc
python -m lab.demo
```

Open lab/index.html. Edit template.html and regenerate with the last command. Optional container build from the root with `docker build -f lab/Dockerfile -t amz-lab .` and `docker run --rm amz-lab`.

## 09 · Rush replenishment

SYN-B from [the existing sample](../data/synthetic_skus.csv) starts with 50 units, five daily sales and a 30-day lead time. Margin before advertising is $20 less $5 landed, $3 referral, $4 fulfillment and $1 returns allowance. We assume constant Poisson demand and no extra advertising. A rush receipt arrives after day five. Demand lost earlier cannot be recovered.

For each lot q from 0 to 150 in tens, use the same 10,000 demand paths (seed 42). Recovered sales R are the smaller of q and unmet demand after delivery under the wait policy. Maximize mean 7R − 2q − 0.50(q − R) under $7q ≤ $1,050. Leftovers retain landed value. The premium applies to every unit. Enumeration evaluates all 16 choices. The demo displays lots from 60 units up plus any smaller selected lot.

The service rule requires positive expected gain and at most 10% probability of losing any sale before regular replenishment. The best feasible lot is 120 units versus 110 without the risk cap. Recheck lead time, costs and demand before approval. Percentiles summarize demand variation. For real inventory, estimate the rate using in-stock exposure and validate against future fully stocked windows. Backtest seasonal changes and variable lead times before use.

## 10 · Incremental paid search contribution

Design a 28-day matched experiment. Group substitute ASINs and shared campaigns into clusters. Match on baseline volume, margin and availability. Randomly assign one cluster in each pair to the higher budget. Hold price and listings fixed. Retain all assigned clusters in analysis, including safety stops. Confirm budget isolation and wait for returns to mature.

Primary outcome per cluster is total paid and organic units times pre-ad unit contribution less spend. Estimate the equal-weight mean of treatment minus control across independent pairs. Use a two-sided paired t interval with n−1 degrees of freedom. Planning assumes a $20 minimum meaningful effect and $40 paired standard deviation, giving 34 pairs at 80% power and 5% significance. Replace both assumptions with business thresholds and historical variance before launch. Defer if independent clusters are scarce.

The generator assigns one of two synthetic clusters per pair to receive seven extra units for $40 incremental spend (seed 2027). The built-in effect is $9. Across 36 pairs, sampling variation yields −$1.31 with a 95% interval of −$20.32 to $17.71. Retain the control budget. Only review expansion when the lower bound exceeds zero and inventory clears the service gate. Reverse if the upper bound is negative. The spend selector holds units fixed, a cost sensitivity check only.

## 11 · Short-history replenishment

[Compare Chronos-Bolt and moving averages under the same inventory policy](../forecasting/README.md).
