SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
       ROUND(AVG(gmv), 2) AS aov
FROM 'data/orders_clean.csv'
WHERE since_launch
GROUP BY period;