## AMZ Command — Operations & Decision Intelligence

[Open the synthetic operations dashboard](command/index.html). Three views: Operations Overview, ASIN Performance Terminal and ASIN Intelligence. Static demo; no Amazon API connection. See [metric definitions and limitations](docs/command.md).

# Truong Minh Hoang

**E-commerce & Marketplace Manager · Commercial Analytics · Growth & Operations**

[hoangtm3979@gmail.com](mailto:hoangtm3979@gmail.com) · Ho Chi Minh City, Vietnam (UTC+7) · Open to remote marketplace operations and launch roles.

**10+ years in e-commerce · 2 Amazon US brands through Brand Registry · 24 ASINs managed · 5 Amazon Ads certifications**

![E-commerce and Amazon career timeline](assets/career-continuity.svg)

I take manufacturer brands onto Amazon US end to end: US trademark applications and Amazon Brand Registry, market research, sales planning, retail packaging, factory production, landed pricing, FBA logistics, listings and advertising. My background in multichannel retail, sales management and digital marketing connects manufacturer capabilities to customer demand.

[Brand projects](#amazon-brand-projects) · [Case studies](#case-studies) · [Amazon Ads certificates (PDF)](credentials/README.md) · [Python decision tool](decision_lab/README.md)

## Amazon brand projects

| Brand | Period | Scope |
|---|---|---|
| [HKK Zippers](https://www.amazon.com/stores/HKKzippers/page/CB319CC6-CB76-40AC-995E-C8BFBDDF3159) | 2024–2025 | US trademark name/logo applications, Brand Registry, market research, packaging, factory production, inbound logistics; 24-ASIN portfolio, 6–7 new product lines generating sales; US, Canada and Mexico marketplace sales |
| [VIVUMAP](https://www.amazon.com/stores/VIVUMAP/page/2AB4A1F9-5146-4462-B630-CEE14734D259) | Mar–Jun 2026 (Freelance) | Amazon Brand Registry enrollment, product listings, A+ Content and Storefront design |

## Case studies

| Case | Results / capabilities |
|---|---|
| [01 · HKK brand & ASIN launch](cases/01-brand-asin-launch.md) | End-to-end manufacturer launch: trademarks, production, packaging, landed pricing, FBA and marketplace operations |
| [02 · Market intelligence](cases/02-market-intelligence.md) | 55-slide product opportunity analysis across herbal tea, dried fruit and spa categories |
| [03 · FBA inventory & Seller Support](cases/03-inventory-and-seller-support.md) | Inventory reconciliation, account issues, review reporting and timely incident response |
| [04 · Replenishment & commercial planning](cases/04-commercial-analysis.md) | Historical 2025 proposal: demand, pricing, packaging, logistics, margin and inventory planning |
| [05 · VIVUMAP brand registration & catalog](cases/05-vivumap-brand-store.md) | Amazon Brand Registry, listing, A+ Content and Storefront design for a second brand |
| [06 · PPC & inventory decision tool](decision_lab/README.md) | Self-built Python tool; contribution, stock-cover checks and automated tests |
| [07 · The best pack changes with the fee schedule](cases/07-profit-optimization.md) | Compare packaging designs, carton capacity, fulfillment bands, TACoS and break-even volume on synthetic data |
| [08 · Shipment optimization](cases/08-shipment-optimization.md) | Explore price thresholds, carton size, replenishment cycles and container headroom |

## Marketplace skills

- **Manufacturer channel launch:** US trademark applications (name and logo), Amazon Brand Registry, market research, sales planning, retail packaging and carton design coordination, factory production orders, dimensional-weight and landed-cost analysis, shipment booking, FBA readiness, catalog and Brand Storefront.
- **Market intelligence:** Seller Central Business Reports, Product Opportunity Explorer, Brand Analytics, Search Query Performance, competitor research, Helium 10.
- **Growth:** Sponsored Products, Sponsored Brands, Sponsored Display, bidding and budget optimization, search and referral traffic, pricing and customer conversion. Client campaign experience managing Google and Meta Ads budgets of **VND 30–50 million/day at peak**.
- **Operations:** FBA shipment coordination, inventory and replenishment, reconciliation, Account Health and Seller Support.
- **Analytics:** Excel/Google Sheets, Python, product economics, ACoS/TACoS, customer behavior and campaign measurement.

## Career & education

| Period | Experience |
|---|---|
| 2011–2013 | Chodientu.vn — E-commerce Sales Team Leader; merchant development, eBay/PayPal cross-border commerce and business payment integration |
| 2014–2022 | AGO Gemstone — Sales Manager & E-commerce (AGO, SNJ jewelry); Google Ads, Facebook Ads, online press placements, multichannel sales and customer analytics |
| 2024–2025 | Hoan My Zipper — Amazon Operations Lead; end-to-end US channel launch: brand protection, factory production, packaging, logistics and marketplace operations |
| Mar–Jun 2026 | VIVUMAP — freelance Amazon Brand Registry enrollment, listings, A+ Content and Storefront design |
| 2024–2026 | Artificial Intelligence, UIT (VNU-HCM) — GPA 8.42/10; academic requirements completed |

Information Technology, HCMUS (VNU-HCM), 2010. Languages: Vietnamese (native), English.

## Amazon Ads Academy

![Five Amazon Ads Academy credentials](assets/amazon-ads-credentials.svg)

[View/download five original certificates (PDF)](credentials/README.md). Awarded July 2025; expiry July 2027.

## Python decision tool for marketplace operations

![PPC and inventory decision workflow](assets/decision-architecture.svg)

I built a [Python tool](decision_lab/README.md) that compares expected contribution from advertising with stock cover and replenishment constraints. It runs on sample SKU data and includes automated tests.

### US FBA packaging calculator

**[Try the US FBA calculator →](https://tdth89.github.io/amz/fba.html)** · Compare packaging, fulfillment fees and monthly profit in your browser.

[Case 07](cases/07-profit-optimization.md) shows how C’s $182 monthly lead becomes a $38 advantage for B under peak fees and Q4 storage. [Case 08](cases/08-shipment-optimization.md) tests how shipment size changes the decision.

*Employer financial reports and account data remain confidential. Storefront links are public project references; visuals summarize the work performed.*

## Commercial Decision Lab extension

[Methods, examples and limitations](docs/commerce_models.md) · [Data policy](docs/data_policy.md)

New executable models cover evidence-aware search-term review, capped budget allocation, ACoS/TACoS, price-sensitive unit economics, demand and replenishment scenarios, and settlement-based cash planning. All new examples are synthetic. These are advisory tools, not live bidding systems or validated ML models.

```bash
python -m unittest discover -s tests -v
```
