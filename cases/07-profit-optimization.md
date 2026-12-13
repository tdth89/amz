# 07 · Amazon Profit Optimization Engine

**Packaging decision lab · Python 3.10+ · Synthetic zipper multipack · USD**

## US peak fee update

**Revised decision with the US peak schedule.** At 1,000 monthly orders, B earns $2,256 and C earns $2,218 after fixed costs. C crosses the 1.75 lb cutoff. Its $0.27 higher fulfillment fee costs $270 per month, which outweighs $218 in combined savings on materials, storage and ocean freight. A earns $454. Verify sealed pack measurements before committing to a redesign.

[Calculator](../fba.html) · [Scenario](../data/packaging_peak.json) · [Rate data](../data/us_peak_2026.json) · [Python](../decision_lab/fba.py)

```bash
python -m decision_lab.profit data/packaging_peak.json
python -m decision_lab.profit data/packaging_peak.json --sweep
```

The calculator uses the US core non-apparel, non-dangerous goods schedule from October 15, 2026 through January 14, 2027. Rates are a snapshot checked December 13, 2026. Columns represent prices below $10, $10 through $50 inclusive and above $50. The estimate includes a 3.5% fuel surcharge. Q4 storage uses $2.40 per cubic foot per month for standard and $1.40 for bulky. Change storage inputs for January. Extra-large, special programs, inventory surcharges, inbound placement and individual discounts require separate verification. Reconcile with Seller Central Fee Preview.

Amazon sources include [fulfillment and surcharge](https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW), [size limits](https://sellercentral.amazon.com/gp/help/external/GG5KW835AHDJCH8W), [shipping weight](https://sellercentral.amazon.com/gp/help/external/GEVWP48HPBLEFJEY) and [storage](https://sellercentral.amazon.com/gp/help/external/GVZX6EAEL2KZ3SGA).

## Original synthetic benchmark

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

### Why the heaviest approved pack wins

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
