# 08 · Shipment optimization

**How much is one more day of stock worth?** This simulation keeps [Case 07](07-profit-optimization.md)’s peak 2026 FBA rates, Q4 storage rates and original 1.80 lb C pack. Demand rises to 10,000 packs per month. Instead of paying $24 per carton, the model compares full, partial and mixed container loads across carton sizes and shipment cycles.

C earns the highest modeled profit among 450 plans. Its fitted 24 × 16 × 8 inch carton brings the top two plans close to the assumed 60 m³ limit.

| Cycle | Packs | Cartons | Volume | Modeled profit / 30 days |
|---|---:|---:|---:|---:|
| 50 days | 16,667 | 1,042 | 58.673 m³ | $50,684.10 |
| 51 days | 17,000 | 1,063 | 59.855 m³ | $50,714.12 |

The extra day earns **$30.02 per month** and leaves just 0.145 m³ of the assumed 60 m³. Between these two plans, favor 50 days if the tighter fit adds more than $30.02 in expected monthly costs.

**[Run the shipment model](../decision_lab/README.md#08--shipment-optimization)** · [Try the packaging calculator](https://tdth89.github.io/amz/fba.html)
