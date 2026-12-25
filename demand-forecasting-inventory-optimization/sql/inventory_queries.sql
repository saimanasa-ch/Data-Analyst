-- Rolling demand and reorder-point inputs by SKU
SELECT sku, date, demand,
  AVG(demand) OVER (PARTITION BY sku ORDER BY date ROWS BETWEEN 27 PRECEDING AND CURRENT ROW) AS demand_28d_avg,
  STDDEV(demand) OVER (PARTITION BY sku ORDER BY date ROWS BETWEEN 27 PRECEDING AND CURRENT ROW) AS demand_28d_sd
FROM daily_sku_demand;

-- Safety stock (95% service level, z = 1.65): 1.65 * sd * SQRT(lead_time)
SELECT sku, AVG(demand) AS mu, STDDEV(demand) AS sd, MAX(lead_time_days) AS lead_time,
  1.65 * STDDEV(demand) * SQRT(MAX(lead_time_days)) AS safety_stock,
  AVG(demand) * MAX(lead_time_days)
    + 1.65 * STDDEV(demand) * SQRT(MAX(lead_time_days)) AS reorder_point
FROM daily_sku_demand GROUP BY sku;
