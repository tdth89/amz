# AMZ Command — Commercial Decision Intelligence
Baseline: 2026-12-24. Existing V1 retained; no release number changed.

## Evidence inventory
Repository contains static ASIN terminal, Python commerce/profit/shipment models, tests and case studies. V1 documentation explicitly identifies synthetic proportional campaign attribution and missing search-term/transaction data. Runtime not independently verified in this audit.

## Delivery backlog
| Priority | Work | Acceptance |
|---|---|---|
| P0 | Metric contracts, hourly freshness, ASIN PPC terminal | Ratio-of-sums, null denominators, provisional labels, campaign drill-down |
| P0 | Orders, returns, inventory and settlement | Reconcile ledgers; account-level AHR/IPI; no double counting |
| P0 | Action queue and journal | Stock guard, margin risk, pause review with evidence |
| P1 | Demand forecast | Rolling backtest, naive baseline, prediction intervals |
| P1 | Budget and capital allocation | Compare constrained policy to baseline, inventory and cash limits |
| P2 | Incrementality and marketing science | Explicit causal assumptions, experiment design, no attribution-as-causality |
| P2 | API and automation | Read-only ingestion first; approval and audit before writes |

## Delivery contract
Business question → metric contract → data validation → baseline → analysis → recommendation → human approval → outcome evaluation.
Every release requires reproducible tests, English documentation, data provenance, limitations and a decision journal. No employer records, customer identifiers, credentials or confidential commercial figures in public artifacts. Synthetic results are not business outcomes.
