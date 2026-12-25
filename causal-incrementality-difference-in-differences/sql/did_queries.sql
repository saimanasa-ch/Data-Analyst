-- Difference-in-differences from a region-week panel
WITH cell AS (
  SELECT treated, post, AVG(orders) AS avg_orders, AVG(revenue) AS avg_revenue
  FROM region_week_panel GROUP BY treated, post
)
SELECT
  (MAX(CASE WHEN treated=1 AND post=1 THEN avg_orders END)
 - MAX(CASE WHEN treated=1 AND post=0 THEN avg_orders END))
-(MAX(CASE WHEN treated=0 AND post=1 THEN avg_orders END)
 - MAX(CASE WHEN treated=0 AND post=0 THEN avg_orders END)) AS did_orders
FROM cell;

-- Pre-trend / event-study gap by week
SELECT week,
  AVG(CASE WHEN treated=1 THEN orders END) - AVG(CASE WHEN treated=0 THEN orders END) AS treated_control_gap
FROM region_week_panel GROUP BY week ORDER BY week;
