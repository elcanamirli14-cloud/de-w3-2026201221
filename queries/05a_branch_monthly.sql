-- 5(a): Filial üzrə aylıq hadisə (bilet) sayı və gəlir (CTE ilə)
WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.month,
        COUNT(f.event_id) AS event_count,
        ROUND(SUM(f.revenue), 2) AS total_revenue
    FROM fact_tickets f
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    JOIN dim_date d   ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.month
)
SELECT branch_name, month, event_count, total_revenue
FROM monthly_branch
ORDER BY branch_name, month;
