# 04 · Commercial decision analysis

**Customer behavior · contribution economics · pricing · advertising · working capital**

![Contribution sensitivity by conversion and CPC](../assets/contribution-sensitivity.svg)

## Pricing and product economics

Start with customer willingness to pay, competitive offers, product differentiation and attainable demand. Evaluate price feasibility against landed cost, platform fees, returns and acquisition cost.

Illustrative unit economics:

| Item | USD per unit |
|---|---:|
| Selling price | 20.00 |
| Landed cost | 5.00 |
| Referral fee | 3.00 |
| Fulfillment fee | 4.00 |
| Returns allowance | 1.00 |
| Pre-ad contribution | 7.00 |

Break-even ACoS = 35%. With 10% ad conversion and $0.50 CPC, expected ad-order contribution is $2; at 5% conversion it is −$3. These simplified examples assume one unit per order and exclude fixed overhead.

## Customer behavior and acquisition

Analyze discovery and conversion by query, ASIN, channel and time period: impressions → clicks → sessions → cart adds → purchases → returns and repeat purchases where measurable. Use consistent denominators and connect customer value to contribution rather than gross revenue.

ACoS = advertising spend / attributed revenue; TACoS = advertising spend / total revenue. Combine these with marginal returns and incrementality experiments to prioritize advertising. Review traffic quality, conversion, product availability and margin before changing budget.

## Working capital and competitive strategy

The historical replenishment proposal considered packaging optimization, freight methods, platform fees, returns, price changes and break-even scenarios. Compare small-batch entry against larger replenishment orders, balancing unit-cost savings, stockout exposure, lead times and downside cash risk. Define decision triggers based on observed demand and economics.

## Decision science roadmap

| Problem | Method | Evaluation |
|---|---|---|
| Demand | Seasonal baseline → quantile forecasting | Rolling-origin forecast error, stockouts |
| ASIN selection | Scorecard → learning to rank | Realized contribution |
| Pricing | Scenario analysis → elasticity modeling | Margin and conversion response |
| PPC | Break-even gate → constrained allocation | Incremental contribution and inventory limits |
| Customer value | Cohort/funnel segmentation → predictive analytics | Calibration and experimental lift |

[Run the Python decision baseline](../decision_lab/README.md).
