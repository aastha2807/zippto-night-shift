WITH night AS (
  SELECT o.city,
         COUNT(*) AS orders,
         SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee - r.rider_cost_per_order - 7) AS margin
  FROM 'data/orders_clean.csv' o
  JOIN 'data/cost_rider_by_hour.csv' r ON r.hour = HOUR(o.created_ist)
  WHERE o.since_launch AND o.is_night
  GROUP BY o.city
),
store_cost AS (
  SELECT city, 2300 * COUNT(*) * (
           SELECT COUNT(DISTINCT CAST(created_ist AS DATE))
           FROM 'data/orders_clean.csv' WHERE since_launch
         ) AS cost
  FROM 'data/stores.csv'
  WHERE night_enabled
  GROUP BY city
)
SELECT city, orders, ROUND((margin - cost) / orders, 2) AS margin_per_night_order
FROM night JOIN store_cost USING (city)
ORDER BY margin_per_night_order;