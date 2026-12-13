-- 5(c): Filial üzrə aylıq gəlir artım faizi (LAG)
WITH monthly_rev AS (
    SELECT
        b.branch_name,
        d.month,
        ROUND(SUM(f.revenue), 2) AS rev
    FROM fact_tickets f
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    JOIN dim_date d   ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.month
)
SELECT
    branch_name,
    month,
    rev,
    LAG(rev) OVER (PARTITION BY branch_name ORDER BY month) AS prev_rev,
    ROUND(
        (rev - LAG(rev) OVER (PARTITION BY branch_name ORDER BY month)) * 100.0
        / LAG(rev) OVER (PARTITION BY branch_name ORDER BY month),
        2
    ) AS growth_pct
FROM monthly_rev
ORDER BY branch_name, month;
