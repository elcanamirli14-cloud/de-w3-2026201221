-- 5(f): Analitik sorğular üçün ART indeksləri
DROP INDEX IF EXISTS idx_fact_viewer;
DROP INDEX IF EXISTS idx_viewer_person;

CREATE INDEX idx_fact_viewer ON fact_tickets(viewer_sk);
CREATE INDEX idx_viewer_person ON dim_viewer(person_id);
