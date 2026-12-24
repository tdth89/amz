CREATE TABLE asin_daily (
 day TEXT NOT NULL, marketplace TEXT NOT NULL, asin TEXT NOT NULL,
 sales_cents INTEGER NOT NULL CHECK(sales_cents>=0), units INTEGER NOT NULL CHECK(units>=0),
 impressions INTEGER NOT NULL CHECK(impressions>=0), clicks INTEGER NOT NULL CHECK(clicks BETWEEN 0 AND impressions),
 spend_cents INTEGER NOT NULL CHECK(spend_cents>=0), attributed_sales_cents INTEGER NOT NULL CHECK(attributed_sales_cents>=0),
 PRIMARY KEY(day,marketplace,asin)
);
CREATE VIEW asin_daily_kpi AS SELECT *, 1.0*spend_cents/NULLIF(attributed_sales_cents,0) AS acos,
 1.0*spend_cents/NULLIF(sales_cents,0) AS tacos,
 1.0*attributed_sales_cents/NULLIF(spend_cents,0) AS roas,
 1.0*clicks/NULLIF(impressions,0) AS ctr,
 1.0*spend_cents/NULLIF(clicks,0)/100 AS cpc_usd FROM asin_daily;
CREATE VIEW asin_period_totals AS SELECT marketplace,asin,SUM(sales_cents) AS sales_cents,SUM(units) AS units,
 SUM(spend_cents) AS spend_cents,1.0*SUM(spend_cents)/NULLIF(SUM(attributed_sales_cents),0) AS acos,
 1.0*SUM(spend_cents)/NULLIF(SUM(sales_cents),0) AS tacos,
 1.0*SUM(attributed_sales_cents)/NULLIF(SUM(spend_cents),0) AS roas FROM asin_daily GROUP BY marketplace,asin;
