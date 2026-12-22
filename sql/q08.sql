WITH night AS (
  SELECT customer_id, COUNT(*) AS orders
  FROM 'data/orders_clean.csv'
  WHERE since_launch AND is_night
  GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers,
       ROUND(100 * AVG((orders >= 2)::INT), 2) AS repeat_pct
FROM night;