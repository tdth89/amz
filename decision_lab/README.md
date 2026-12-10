# 06 · PPC & inventory decision tool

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
2. Incrementality and marginal contribution estimation.
3. Constrained multi-SKU budget allocation.
4. Decision evaluation against contribution, availability and risk.
