-- 5(b): Hər ayın top-3 filmi (DENSE_RANK + DuckDB QUALIFY)
SELECT
    d.month,
    fm.title,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    DENSE_RANK() OVER (PARTITION BY d.month ORDER BY SUM(f.revenue) DESC) AS rnk
FROM fact_tickets f
JOIN dim_date d  ON f.date_key = d.date_key
JOIN dim_film fm ON f.film_sk = fm.film_sk
GROUP BY d.month, fm.title
QUALIFY rnk <= 3
ORDER BY d.month, rnk, fm.title;
