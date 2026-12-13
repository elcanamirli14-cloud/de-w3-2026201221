-- Ən çox dəyişiklik (versiya) olan tamaşaçının bütün SCD Tip 2 versiyaları
WITH top_viewer AS (
    SELECT person_id
    FROM dim_viewer
    GROUP BY person_id
    ORDER BY COUNT(*) DESC, person_id ASC
    LIMIT 1
)
SELECT v.viewer_sk, v.person_id, v.name, v.branch, v.plan,
       v.valid_from, v.valid_to, v.is_current
FROM dim_viewer v
JOIN top_viewer t ON v.person_id = t.person_id
ORDER BY v.valid_from;
