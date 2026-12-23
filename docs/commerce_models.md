# Commercial decision models

Run `python -m unittest discover -s tests -v` from the repository root. The new `decision_lab.commerce` module is standard-library Python, advisory only.

| Case | Decision | Implementation |
|---|---|---|
| 09 | Validate search terms under limited evidence | `search_term`: Wilson interval, contribution per converted click, review gates |
| 10 | Allocate constrained PPC budgets | `allocate_budget`: capped greedy allocation, eligibility gates |
| 11 | Monitor paid and unattributed revenue | `growth`: ACoS, TACoS; no causal attribution |
| 12 | Reprice under fee changes | `economics`: price-linked referral, reserve and marketing rates |
| 13 | Plan demand and replenishment | `demand_plan`, `replenish`: deterministic scenarios, inventory position |
| 14 | Manage settlement-dependent cash | `cash_plan`: cash shortfall and scheduled receipts |

```python
from decision_lab.commerce import search_term, economics, cash_plan
print(search_term(120, 18, 48, 9))
print(economics(25, 6, 5, .15, .12, .03))
print(cash_plan(500, [{'receipts': 0, 'outflows': 700},
                      {'receipts': 900, 'outflows': 100}]))
```

All numbers above are synthetic. Search-term intervals assume independent converted clicks; repeated monitoring and attribution lag can invalidate nominal coverage. A scale recommendation is a human review, not an automatic bid change. Budget scores and eligibility are external assumptions; greedy allocation does not estimate marginal incrementality. Unit-session rate is units per session, not necessarily order probability. Demand is a scenario, not a trained forecast. Replenishment assumes inbound arrives on time; cash planning uses period-end net flows and may miss intraperiod liquidity gaps. Referral rates are configurable assumptions, not live Amazon quotes. Existing packaging and shipment models remain separate and unchanged.

## Roadmap (not implemented)

Market sizing and seasonal portfolio selection; query relevance and rank monitoring; robust 3D cartonization and dimensional tolerances; AWD cost scenarios; probabilistic forecasts and backtesting; integrated dashboard; incrementality experiments. Validate against public or synthetic data before any production use.
