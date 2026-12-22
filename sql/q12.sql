WITH night AS (
  SELECT customer_id, COUNT(*) AS orders
  FROM 'data/orders_clean.csv'
  WHERE since_launch AND is_night
  GROUP BY customer_id
),
per_group AS (
  SELECT e.experiment_group,
         SUM(COALESCE(n.orders, 0)) / COUNT(*) AS orders_per_user
  FROM 'data/experiment_assignment.csv' e
  LEFT JOIN night n USING (customer_id)
  GROUP BY e.experiment_group
)
SELECT ROUND(f.orders_per_user, 4) AS free_delivery,
       ROUND(c.orders_per_user, 4) AS control,
       ROUND(100 * (f.orders_per_user / c.orders_per_user - 1), 2) AS lift_pct
FROM per_group f, per_group c
WHERE f.experiment_group = 'free_delivery' AND c.experiment_group = 'control';