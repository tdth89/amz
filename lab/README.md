# Inventory and advertising decisions

[Open the interactive demo](https://tdth89.github.io/amz/lab/) · [Inventory model](bridge.py) · [Matched experiment](ppc.py)

Synthetic examples in USD. The page runs locally without credentials or external scripts. The PPC experiment is independent of the inventory scenarios. No orders or bids are submitted.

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

For each lot q from 0 to 150 in tens, use the same 10,000 demand paths (seed 42). Recovered sales R are the smaller of q and unmet demand after delivery under the wait policy. Maximize mean 7R − 2q − 0.50(q − R) under $7q ≤ $1,050. Leftovers retain landed value. The premium applies to every unit. Enumeration evaluates all 16 choices. The demo displays all feasible cash lots.

The service rule requires positive expected gain and at most 10% probability of losing any sale before regular replenishment. The best feasible lot is 120 units versus 110 without the risk cap. Recheck lead time, costs and demand before approval. Percentiles summarize demand variation. For real inventory, estimate the rate using in-stock exposure and validate against future fully stocked windows. Backtest seasonal changes and variable lead times before use.

## 10 · Incremental paid search contribution

Design a 28-day matched experiment. Group substitute ASINs and shared campaigns into clusters. Match on baseline volume, margin and availability. Randomly assign one cluster in each pair to the higher budget. Hold price and listings fixed. Retain all assigned clusters in analysis, including safety stops. Confirm budget isolation and wait for returns to mature.

Primary outcome per cluster is total paid and organic units times pre-ad unit contribution less spend. Estimate the equal-weight mean of treatment minus control across independent pairs. Use a two-sided paired t interval with n−1 degrees of freedom. Planning assumes a $20 minimum meaningful effect and $40 paired standard deviation, giving 34 pairs at 80% power and 5% significance. Replace both assumptions with business thresholds and historical variance before launch. Defer if independent clusters are scarce.

The generator assigns one of two synthetic clusters per pair to receive seven extra units for $40 incremental spend (seed 2027). The built-in effect is $9. Across 36 pairs, sampling variation yields −$1.31 with a 95% interval of −$20.32 to $17.71. Retain the control budget. Only review expansion when the lower bound exceeds zero and inventory clears the service gate. Reverse if the upper bound is negative. The spend selector holds units fixed, a cost sensitivity check only.

### Scenario 03 · Cold-start demand in the live lab

Choose a forecast SKU, then apply the forecast to scenario 01. The same warehouse assumptions let you isolate the impact of changing demand. The 24 SYN identifiers refer to the forecasting benchmark. DEMO identifiers in the operations terminal belong to a separate sample.

The build reads [archived model output](../forecasting/daily.csv) and [observed history](../forecasting/history.csv). For a fresh model run follow the forecasting instructions and rebuild this page. GitHub Pages serves precomputed outputs. It sends no data to an inference server.

For each SKU, [cold.py](cold.py) draws 10,000 paths for days 1–30. A Gaussian copula with illustrative latent correlation 0.25 couples daily marginal forecasts. Linear interpolation connects P10, P25, P50, P75 and P90. Extend the outer slopes to probabilities zero and one, floor at zero, and round to whole units. Tail truncation and correlation affect risk. Percentiles of path totals differ from the sum of daily percentiles and from the 42-day calibrated benchmark. The rush optimizer scores early losses and later unmet demand separately.

### Reproduce the coverage snapshot

From a fresh Python 3.12 environment install the lab requirements, then run the following from the repository root. The tests consume existing forecasting artifacts. The measured scope excludes the browser and model-weight inference is not exercised by this suite.

```sh
python -m pip install coverage==7.18.0
python -m coverage run --source=lab.bridge,lab.ppc,lab.cold,src.forecasting.chronos_engine -m pytest -q lab/tests forecasting/tests
python -m coverage report > lab/coverage.txt
```

The [availability query](sql/availability.sql) preserves observed sales and flags potential censoring. The [holdout query](sql/holdout.sql) consumes assigned clusters with a unique pair and arm key. The builder rejects incomplete pairs. The SQL results are checked against the paired Python estimate.
