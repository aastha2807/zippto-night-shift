WITH orders AS (
  SELECT o.is_night,
         0.22 * (o.gmv - o.discount) + o.delivery_fee - r.rider_cost_per_order - 7 AS margin
  FROM 'data/orders_clean.csv' o
  JOIN 'data/cost_rider_by_hour.csv' r ON r.hour = HOUR(o.created_ist)
  WHERE o.since_launch
),
store_cost AS (
  SELECT 2300 * COUNT(*) * (
           SELECT COUNT(DISTINCT CAST(created_ist AS DATE))
           FROM 'data/orders_clean.csv' WHERE since_launch
         ) AS total
  FROM 'data/stores.csv'
  WHERE night_enabled
)
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
       COUNT(*) AS orders,
       ROUND(AVG(margin), 2) AS before_store_cost,
       ROUND((SUM(margin) - CASE WHEN is_night THEN ANY_VALUE(total) ELSE 0 END) / COUNT(*), 2) AS margin_per_order
FROM orders, store_cost
GROUP BY is_night;