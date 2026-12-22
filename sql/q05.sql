SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
       ROUND(100 * AVG((delivered_minutes <= promised_minutes)::INT), 2) AS on_time_pct
FROM 'data/orders_clean.csv'
WHERE since_launch
GROUP BY period;