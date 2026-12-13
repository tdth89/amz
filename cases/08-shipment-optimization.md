# 08 · Zipper pricing and replenishment

A manual zipper packaging review in July 2024 took about a week. This reconstruction uses synthetic costs and a separate US peak 2026 fee scenario from [case 07](07-profit-optimization.md). No historical invoices or actual sales are represented.

## Two separate experiments

1. A light eligible pack at $9.99 contributes $1.733 after 15% referral, 15% TACoS, $3.26 fulfillment and $2 other costs. At $10 the modeled fee jumps to $4.11. At $11.49 the pack contributes $1.933 and needs 897 sales to match 1,000 at $9.99. Validate price-specific conversion before changing the listing.
2. For a $40 set, hold demand fixed and vary packaging, carton and cycle. Run from the repository root with Python 3.

~~~sh
python -m decision_lab.shipment > plans.csv
python -m decision_lab.shipment --monthly 10000 --buffer 15 --limit 20000 --lcl 150 --fcl 6000 > constrained.csv
python -m unittest discover -s tests
~~~

Open plans.csv in a spreadsheet. Each row is one feasible design, carton and cycle with its cheapest freight mode. Sort profit_month descending. The baseline checks five combinations over days 1–90. D fails QA. The first two rows illustrate the decision.

|Design C, 24 × 16 × 8 in inside|Units|Cartons|m³|Monthly model profit|
|---|---:|---:|---:|---:|
|51 days|17,000|1,063|59.855|$50,714.12|
|50 days|16,667|1,042|58.673|$50,684.10|

The extra day earns $30.02 per 30 days. Prefer 50 days if the additional expected monthly cost of tighter loading exceeds that gain. Confirm actual loading and weight with the forwarder.

## Audit the assumptions

Each sale leaves $13.40 after $7.20 production, $1.20 customs, $3.20 other logistics, 15% referral, 17.5% TACoS and 5% reserve. Deduct retail material, fulfillment, monthly freight, average storage and $2,000 overhead. This is a scenario estimate before taxes. Replace the reserve with measured losses when available.

Allow 30 lb of contents, add 0.5 in per dimension and 0.6 kg per carton. Treat partial cartons as full for transport. Compare LCL ($150 per revenue ton, minimum one), FCL ($6,000 per 60 m³ and 20 t usable) and a mixed load ($200 extra). Add $350 per dispatch and $2 per carton. Multiply by monthly demand divided by batch. Storage uses $2.40 per cubic foot per month on half a batch plus safety stock. Peak stock cannot exceed 50,000 units by default.

This steady-state screen omits exact pallet layout, financing, aged inventory, placement surcharges and demand uncertainty. Check [Amazon fees](https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW) and obtain carrier quotes before use. Backtest forecasts by time and rerun with low and high demand. Require human approval before booking.
