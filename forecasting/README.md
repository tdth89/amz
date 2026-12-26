# 11 · Short-history replenishment with Chronos-Bolt

**Decision.** Start field validation with the moving average and a calibrated Newsvendor policy. Keep Chronos-Bolt Small as a challenger. In this synthetic benchmark, changing the ordering rule delivered greater savings than switching to the foundation model.

[Engine](../src/forecasting/chronos_engine.py) · [Backtest](backtest.py) · [SKU decisions](results.csv) · [20 cohorts](sensitivity.csv) · [Tests](tests/test_engine.py)

## Cost of missing the 42-day demand target

USD penalties for 24 synthetic SKUs in the first holdout (seed 811). All methods see the same inventory positions, history, carton sizes and cash limits.

| Method | Shortage | Surplus | Total |
|---|---:|---:|---:|
| Moving average + 12 safety units | $1,632 | $1,570 | **$3,202** |
| Moving average + calibrated Newsvendor | $112 | $3,254 | $3,366 |
| Chronos-Bolt + calibrated Newsvendor | $584 | $3,708 | $4,292 |

Bolt cost 34.04% more than the fixed baseline here. Lower shortage penalties came at the price of higher surplus. Its P80 target covered actual demand on 21 of 24 series.

### Sensitivity across 20 cohorts of 24 SKUs

Includes the first holdout. Seeds 811–830 share a single calibration cohort. All 480 series use the same synthetic demand process.

| Method | Shortage | Surplus | Total | Saving vs fixed |
|---|---:|---:|---:|---:|
| Moving average + fixed buffer | $62,056 | $19,618 | $81,674 | — |
| Moving average + calibrated Newsvendor | $17,168 | $43,916 | **$61,084** | **25.21%** |
| Bolt + calibrated Newsvendor | $16,728 | $57,150 | $73,878 | 9.55% |

Bolt beat the fixed rule in 14 cohorts and beat the matched moving-average policy in one. Against the matched policy, Bolt saved $440 in shortages and added $13,234 in surplus. These are simulated costs. Validate on real in-stock exposure and rolling forecast origins before selecting a policy for live replenishment.

## Reproduce from the repository root

Use Linux x86-64, Python 3.12 and a separate virtual environment. The test suite uses the checked-in snapshot and runs offline after dependency installation.

```sh
python -m venv .venv-forecast
. .venv-forecast/bin/activate
python -m pip install -r forecasting/requirements.txt
python -m pytest -q forecasting/tests
python -m forecasting.backtest
```

The first inference downloads [amazon/chronos-bolt-small](https://huggingface.co/amazon/chronos-bolt-small/tree/a910a04544e1ca518777f0ebc30f0ca2a0ea08bb). For offline inference set BOLT_PATH to a local directory containing config.json and model.safetensors from that revision. The reference run used CPU float32 and the local snapshot. Outputs include history.csv, daily.csv, results.csv and sensitivity.csv. Daily columns are marginal forecasts for the first cohort. The holdout file contains all three decisions per SKU.

```sh
docker build -f forecasting/Dockerfile -t amz-forecast .
docker run --rm -v amz-hf:/cache amz-forecast
```

## Forecast to order

1. Generate 14–21 calendar days of history per SKU with weekly variation, random trends, Poisson demand and two zero-capacity days. The inventory position is simulated separately. Flag potentially censored days using zero ending inventory. A known exposure flag overrides that proxy. Keep genuine zero sales and the original sales log. Fewer than seven usable days triggers manual review. New products with no history need a separate analog or launch prior.
2. Use the mean of all available history or the sum of 42 daily Bolt medians as a central estimate A. The latter is an anchor. Daily quantiles alone do not identify the quantile of cumulative demand.
3. On 240 separate calibration SKUs (seed 810), compute each method's relative errors (actual total − A) / max(A, 1). For each holdout anchor B, form 240 total-demand scenarios max(0, B + max(B, 1) × error). This assumes transferable errors across SKUs. The pretrained model runs zero-shot. The inventory layer uses labeled calibration data. The experiment is a cross-sectional holdout at one origin per SKU.
4. Set shortage to $8 and surplus to $2 per unit. The empirical critical fractile is 8 / (8 + 2) = 0.8. Subtract inventory position (on-hand + eligible inbound − backorders). Compare the affordable cartons immediately below and above the target gap. Convex loss makes these sufficient. Prefer the smaller lot on a tie. The fixed baseline rounds up. Each carton holds 12 units at $5 each, with a $1,200 cap per SKU.
5. Score $8 × unmet units + $2 × excess units at the horizon. This single-period approximation nets demand over 35 lead days and seven review days, assuming backorders. For lost sales before receipt, use the [timed bridge model](../lab/README.md) and confirm arrival dates.

## Review and reversal

SYN-01 has a Bolt-based P80 of 441.5 and a position of 254. Review 16 cartons (192 units, $960). Cancel that proposed purchase if position reaches 442 before approval. Recompute if costs or timing change. The deterministic summary is authoritative. The optional copilot_payload function prepares an explanation request with no tools. No external LLM or purchasing API is invoked.
