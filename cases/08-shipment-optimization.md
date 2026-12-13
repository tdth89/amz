# 08 · Shipment optimization

In July 2024, I spent about a week comparing zipper packaging by hand. I rebuilt the decision with synthetic data.

**Is one more day of inventory worth nearly filling the container?** At 10,000 packs per month, C wins with a fitted carton and flexible shipping cycles. Case 07 used a fixed freight cost per carton.

| Cycle | Packs | Cartons | Volume | Monthly profit |
|---|---:|---:|---:|---:|
| 50 days | 16,667 | 1,042 | 58.673 m³ | $50,684.10 |
| 51 days | 17,000 | 1,063 | 59.855 m³ | $50,714.12 |

The extra day earns **$30.02 per month** and leaves just 0.145 m³ of the assumed 60 m³. Choose 50 days if the tighter fit adds more than $30.02 in expected monthly costs.

**[Run the shipment model](../decision_lab/README.md#08--shipment-optimization)** · [Try the packaging calculator](https://tdth89.github.io/amz/fba.html)
