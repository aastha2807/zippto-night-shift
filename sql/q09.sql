SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
       ROUND(100 * SUM(refund) / SUM(gmv), 2) AS refund_rate_pct
FROM 'data/orders_clean.csv'
WHERE since_launch
GROUP BY period;