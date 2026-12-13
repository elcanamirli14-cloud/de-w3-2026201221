-- 5(e): Tamaşaçının filialı üzrə gəlir — SCD 2 (tarixi filial) vs SCD 1 (cari filial)
WITH scd2_rev AS (
    SELECT v.branch, ROUND(SUM(f.revenue), 2) AS rev_scd2
    FROM fact_tickets f
    JOIN dim_viewer v ON f.viewer_sk = v.viewer_sk
    GROUP BY v.branch
),
scd1_rev AS (
    SELECT vc.branch, ROUND(SUM(f.revenue), 2) AS rev_scd1
    FROM fact_tickets f
    JOIN dim_viewer vh ON f.viewer_sk = vh.viewer_sk
    JOIN dim_viewer vc ON vh.person_id = vc.person_id AND vc.is_current = TRUE
    GROUP BY vc.branch
)
SELECT
    s2.branch,
    s2.rev_scd2,
    s1.rev_scd1,
    ROUND(s1.rev_scd1 - s2.rev_scd2, 2) AS diff_scd1_minus_scd2
FROM scd2_rev s2
JOIN scd1_rev s1 ON s2.branch = s1.branch
ORDER BY s2.branch;
