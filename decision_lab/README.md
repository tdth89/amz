# Decision lab

## 06 · PPC & inventory decision tool

**Self-built Python tool · sample SKU data · six automated tests**

![Decision architecture](../assets/decision-architecture.svg)

The lab evaluates whether an ASIN is ready for a limited PPC growth test by combining price, fees, ad conversion, CPC, inventory and replenishment lead time. Recommendations include the inputs, calculated metrics, decision reason, policy version and human approval requirement.

## Run

Python 3.10+; standard library only. From the repository root:

```bash
python -m decision_lab.policy data/synthetic_skus.csv
python -m unittest discover -s tests -v
```

## Decision scenarios

| Synthetic SKU | Situation | Recommendation |
|---|---|---|
| SYN-A | Positive contribution; adequate stock | REVIEW_LIMITED_TEST |
| SYN-B | Insufficient protected stock cover | HOLD_SCALE |
| SYN-C | Negative expected ad-order contribution | REVIEW_ECONOMICS |
| SYN-D | Missing conversion input | REVIEW_DATA |

## Calculations

![Contribution sensitivity](../assets/contribution-sensitivity.svg)

- Pre-ad contribution = price − landed cost − referral fee − fulfillment fee − returns allowance.
- Break-even ACoS = pre-ad contribution / price.
- Break-even CPC = pre-ad contribution × CVR.
- Expected ad-order contribution = pre-ad contribution − CPC / CVR.
- Stock cover = sellable stock / expected daily demand.

Stock cover must exceed lead time plus the configured buffer (seven days by default). Input validation catches missing, invalid and nonfinite values. The model uses point estimates and single-unit orders; positive contribution metrics are evaluated alongside stock constraints.

## Planned improvements

1. Forecast intervals and rolling-origin backtesting.
2. Validate the [matched PPC experiment](../lab/README.md) on independent campaign clusters.
3. Constrained multi-SKU budget allocation.
4. Decision evaluation against contribution, availability and risk.

## 07 · Packaging and profit

[Open the calculator](https://tdth89.github.io/amz/fba.html) · [Scenario](../data/packaging_peak.json) · [Rate data](../data/us_peak_2026.json)

The peak example favors B by $38 per month. The original example below uses a different fulfillment schedule and storage rate. All commands run from the repository root.

**Next rate card.** The [US fee changes](https://sellercentral.amazon.com/help/hub/reference/external/GMUTB89XM7AATPR3) take effect January 15, 2027. Add a separate option after verifying the US standard and bulky tiers, weight rules and surcharge. Test both sides of every cutoff in Python and HTML. Preserve the peak snapshot for comparison.

```bash
python -m decision_lab.profit data/packaging_peak.json
python -m decision_lab.profit data/packaging_peak.json --sweep
```

The calculator uses the US core non-apparel, non-dangerous goods schedule from October 15, 2026 through January 14, 2027. Rates are a snapshot checked December 13, 2026. Columns represent prices below $10, $10 through $50 inclusive and above $50. The estimate includes a 3.5% fuel surcharge. Q4 storage uses $2.40 per cubic foot per month for standard and $1.40 for bulky. Change storage inputs for January. Extra-large, special programs, inventory surcharges, inbound placement and individual discounts require separate verification. Reconcile with Seller Central Fee Preview.

Amazon sources include [fulfillment and surcharge](https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW), [size limits](https://sellercentral.amazon.com/gp/help/external/GG5KW835AHDJCH8W), [shipping weight](https://sellercentral.amazon.com/gp/help/external/GEVWP48HPBLEFJEY) and [storage](https://sellercentral.amazon.com/gp/help/external/GVZX6EAEL2KZ3SGA).

## Original synthetic benchmark · illustrative fees only

Which pack should go to a factory trial? At 1,000 orders per month, **C earns $2,104 more than A** in this simulation. Its advantage over B is just **$182 a month**. An additional $0.182 of damage or handling cost per order would erase that lead.

[Python model](../decision_lab/profit.py) · [Editable assumptions](../data/packaging_demo.json) · [Tests](../tests/test_profit.py) · [PPC and inventory checks](../decision_lab/README.md)

## Factory trial shortlist

Each order contains one retail pack priced at $40. All designs face the same demand and $2,000 in monthly fixed costs. The review gate requires a passed quality check, feasible packing, a supported fee band, at least 10% contribution after reserve and positive monthly operating profit.

| Pack | Size (in) | Packs/carton | Cartons shipped | Fulfillment/pack | Contribution | Monthly profit | Outcome |
|---|---|---:|---:|---:|---:|---:|---|
| A | 12 × 8 × 4 | 12 | 84 | $7.50 | 6.71% | $684 | Below target |
| B | 12 × 8 × 2.5 | 18 | 56 | $6.00 | 11.515% | $2,606 | Eligible |
| **C** | **12 × 8 × 2** | **16** | **63** | **$6.00** | **11.97%** | **$2,788** | **Review first** |
| D | 12 × 8 × 1 | — | — | — | — | — | Failed QA |

### Why C wins with illustrative fees

C fits 24 units by volume. At 1.8 lb each, a 30 lb payload permits only 16. Compared with B, C needs seven more cartons and costs $168 more in sea freight. Its material and storage savings reach $350 per month.

| Monthly change from A to C | Profit impact |
|---|---:|
| Lower fulfillment band | +$1,500 |
| 21 fewer cartons at $24 | +$504 |
| Less storage space | +$200 |
| Added packaging cost | −$100 |
| **Total** | **+$2,104** |

Before approving a run, weigh sealed samples, confirm the fee preview, verify protective performance and compare actual freight quotes. Keep B as a fallback if the additional cost of C exceeds its advantage.

## Reproduce the decision

From the repository root, using only the Python standard library:

```bash
python -m decision_lab.profit
python -m decision_lab.profit data/packaging_demo.json --sweep
python -m unittest discover -s tests -v
```

Copy the JSON input to model a different SKU. The CLI accepts a file path and emits JSON. Decimal values are encoded as strings to preserve precision. A null candidate means no design passed all gates.

| Factory cost | TACoS | Flat reference margin | C operating profit | Review candidate |
|---:|---:|---:|---:|---|
| 16% | 15% | 14% | $4,588 | C |
| 18% | 17.5% | 9.5% | $2,788 | C |
| 20% | 20% | 5% | $988 | None |

In the last row C still earns a profit, but its contribution falls to 7.47%. The sweep replaces both factory cost and ad spend in each scenario.

## Model boundaries

- **Reference budget.** Other logistics including storage 10%, fulfillment 15%, referral 15%, ocean 5%, customs and packaging 5%, reserve 5%. These sum to 55% before production and ads.
- **Physical model.** Actual scenario inputs replace the reference percentages. Factory, customs, packaging and other logistics are dollars per unit. Other logistics excludes storage, ocean and fulfillment. The reserve covers residual losses only. Fixed costs are deducted once per month.
- **Packing.** Test all six axis permutations in a single uniform grid. Cap capacity by weight and charge every started carton. The estimate excludes mixed orientations, pallet utilization and container booking minimums.
- **Fees.** Billable lb equals the larger of actual weight and volume in cubic inches divided by the configured divisor. Select the first inclusive weight band. The sample fee bands and storage rates are fictional. Production use requires verified size, price, category, country, date and surcharge rules.
- **Inventory.** Storage per unit sold equals package volume in cubic feet × monthly rate × average days held / 30. Replenishment and sell-through are steady. Demand and return rates are held constant across designs.
- **Ads.** Choose one mode. Replace the entire ads object with `{"cpc": 0.90, "cvr": 0.15, "paid_share": 0.50}` to spend $3 per total order. Cost per attributed order is CPC / click conversion rate. Equal paid and organic order values are assumed. A negative maximum TACoS means the target is unreachable even at zero ad spend.
- **Break-even.** Find the first positive order count covering fixed costs and whole-carton charges. Profit may dip again each time another carton is opened. C first breaks even at 421 orders. Its maximum TACoS for the contribution target at 1,000 orders is 19.47%.
- **Scope.** The model enumerates supplied designs and ranks eligible options by modeled operating profit before interest and income tax. It uses no seller accounts, employer records or live marketplace data. Forecasting, price elasticity and automated ad bidding are outside this sample.

### Two independent weight thresholds

Hold C at 12 × 8 × 2 inches. Dimensional weight is about 1.38 lb. The 30 lb payload permits 17 packs at or below 30/17 ≈ 1.7647 lb. The lower fulfillment rate requires billable weight at or below 1.75 lb. At 1.76 lb only freight improves, raising monthly profit to $2,314. At 1.75 lb both savings apply and profit reaches $2,584. The spreadsheet-style calculator holds all other inputs fixed.

## 08 · Shipment optimization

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

The 450 candidates comprise five pack/carton combinations × 90 cycles, each priced at its least expensive modeled freight mode. With the original weights, the best B plan earns $49,297.10 per 30 days versus $50,714.12 for C. The resulting $1,417.02 gap applies only to these inputs.

## Audit the assumptions

Each sale leaves $13.40 after $7.20 production, $1.20 customs, $3.20 other logistics, 15% referral, 17.5% TACoS and 5% reserve. Deduct retail material, fulfillment, monthly freight, average storage and $2,000 overhead. This is a scenario estimate before taxes. Replace the reserve with measured losses when available.

Allow 30 lb of contents, add 0.5 in per dimension and 0.6 kg per carton. Treat partial cartons as full for transport. Compare LCL ($150 per revenue ton, minimum one), FCL ($6,000 per 60 m³ and 20 t usable) and a mixed load ($200 extra). Add $350 per dispatch and $2 per carton. Multiply by monthly demand divided by batch. Storage uses $2.40 per cubic foot per month on half a batch plus safety stock. Peak stock cannot exceed 50,000 units by default.

This steady-state screen omits exact pallet layout, financing, aged inventory, placement surcharges and demand uncertainty. Check [Amazon fees](https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW) and obtain carrier quotes before use. Backtest forecasts by time and rerun with low and high demand. Require human approval before booking.

## 09–10 · Inventory risk and PPC incrementality

[Interactive scenarios](https://tdth89.github.io/amz/lab/) · [Reproduction guide](../lab/README.md)
