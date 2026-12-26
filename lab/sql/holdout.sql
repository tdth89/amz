-- SQLite. One complete 28-day outcome per assigned cluster, including safety stops.
WITH outcomes AS (
  SELECT pair_id, arm, units * margin - spend AS contribution
  FROM clusters
), pairs AS (
  SELECT pair_id,
         MAX(CASE WHEN arm = 'test' THEN contribution END) AS test_cm,
         MAX(CASE WHEN arm = 'control' THEN contribution END) AS control_cm,
         COUNT(*) AS n
  FROM outcomes GROUP BY pair_id
)
SELECT pair_id, test_cm, control_cm,
       CASE WHEN n = 2 THEN test_cm - control_cm END AS delta
FROM pairs ORDER BY pair_id;
