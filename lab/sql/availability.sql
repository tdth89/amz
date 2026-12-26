-- SQLite. One observed row per SKU and day. Preserve original sales.
WITH exposure AS (
  SELECT sku, day, sales, ending,
         COALESCE(censored, CASE WHEN ending = 0 THEN 1 ELSE 0 END) AS masked
  FROM history
)
SELECT sku, day, sales, ending, masked,
       CASE WHEN masked = 0 THEN sales END AS model_units,
       SUM(1 - masked) OVER (
         PARTITION BY sku ORDER BY day ROWS UNBOUNDED PRECEDING
       ) AS usable_days
FROM exposure
ORDER BY sku, day;
