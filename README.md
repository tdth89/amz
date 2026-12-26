# AMZ Command

Marketplace operations dashboard and commercial analytics toolkit.

[Operations dashboard](https://tdth89.github.io/amz/command/) · [FBA calculator](https://tdth89.github.io/amz/fba.html) · [Python decision lab](decision_lab/README.md)

[Interactive inventory and PPC lab](https://tdth89.github.io/amz/lab/) · [Python models, assumptions and tests](lab/README.md)

Explore 10,000 demand paths and a matched PPC holdout with 36 synthetic pairs. The lab uses a separate Python environment.

[Short-history demand forecasting](forecasting/README.md) · Chronos-Bolt Small, moving averages and carton-level Newsvendor decisions across 20 synthetic cohorts.

## Features

| Component | Scope |
|---|---|
| ASIN terminal | Sales, units, advertising spend, ACoS, TACoS, ROAS and stock cover |
| Commercial models | Search-term review, budget allocation, pricing and contribution |
| Fulfillment models | Packaging, FBA fees, shipment and replenishment scenarios |
| Cash planning | Settlement-based cash scenarios |

The dashboard and model examples use synthetic data. [Metric definitions](docs/command.md) · [Model methodology](docs/commerce_models.md)

## Run

Open `command/index.html` in a browser.

```bash
python -m unittest discover -s tests -v
```

## Selected case studies

- [Packaging and fulfillment economics](cases/07-profit-optimization.md)
- [Shipment optimization](cases/08-shipment-optimization.md)

[Professional profile](https://github.com/hoangtm3979) · [Amazon Ads certifications](credentials/README.md)
