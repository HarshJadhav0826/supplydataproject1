-- name: supplier_scorecard
SELECT s.supplier_name, COUNT(*) AS received_pos,
  ROUND(100.0*AVG(p.received_date <= p.promised_date AND p.received_qty >= p.ordered_qty),1) AS otif_pct,
  ROUND(AVG((julianday(p.received_date)-julianday(p.order_date))/7.0),1) AS avg_lead_weeks,
  ROUND(100.0*SUM(p.defect_qty)/SUM(p.received_qty),2) AS defect_pct
FROM purchase_orders p JOIN suppliers s USING (supplier_id)
WHERE p.received_date IS NOT NULL GROUP BY 1 ORDER BY otif_pct DESC;

-- name: fill_rate_by_category
SELECT p.category, ROUND(100.0*SUM(i.units_sold)/SUM(i.demand),2) AS fill_rate_pct,
  ROUND(SUM((i.demand-i.units_sold)*p.unit_cost)) AS unmet_demand_at_cost
FROM inventory_weekly i JOIN products p USING (sku) GROUP BY 1 ORDER BY fill_rate_pct;

-- name: stockout_skus
SELECT sku, SUM(units_sold < demand) AS stockout_weeks, SUM(demand-units_sold) AS lost_units
FROM inventory_weekly GROUP BY sku ORDER BY lost_units DESC LIMIT 10;

-- name: monthly_trend
WITH m AS (SELECT strftime('%Y-%m', week) AS month, SUM(demand) AS demand, SUM(units_sold) AS sold
           FROM inventory_weekly GROUP BY 1)
SELECT month, demand, sold, ROUND(100.0*sold/demand,1) AS fill_rate_pct,
  demand - LAG(demand) OVER (ORDER BY month) AS demand_change FROM m ORDER BY month;
