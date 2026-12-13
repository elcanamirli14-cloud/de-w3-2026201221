-- Həftə 3: Kinoteatr domeninə uyğun Ulduz Sxemi (Star Schema) — DuckDB DDL
-- Tələbə: Elcan Əmirli | ID: M2026201221 (2026201221)

DROP TABLE IF EXISTS fact_tickets;
DROP TABLE IF EXISTS dim_viewer;
DROP TABLE IF EXISTS dim_film;
DROP TABLE IF EXISTS dim_branch;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key    INTEGER PRIMARY KEY,
    full_date   DATE NOT NULL UNIQUE,
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day         INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    quarter     INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    day_of_week INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6)
);

CREATE TABLE dim_branch (
    branch_sk   INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_film (
    film_sk     INTEGER PRIMARY KEY,
    item_id     INTEGER NOT NULL UNIQUE,
    title       VARCHAR NOT NULL,
    category    VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price       DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

CREATE TABLE dim_viewer (
    viewer_sk   INTEGER PRIMARY KEY,
    person_id   INTEGER NOT NULL,
    name        VARCHAR NOT NULL,
    branch      VARCHAR NOT NULL,
    plan        VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from  DATE NOT NULL,
    valid_to    DATE NOT NULL,
    is_current  BOOLEAN NOT NULL,
    CHECK (valid_to >= valid_from)
);

CREATE TABLE fact_tickets (
    event_id    INTEGER PRIMARY KEY,
    date_key    INTEGER NOT NULL REFERENCES dim_date(date_key),
    viewer_sk   INTEGER NOT NULL REFERENCES dim_viewer(viewer_sk),
    film_sk     INTEGER NOT NULL REFERENCES dim_film(film_sk),
    branch_sk   INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    revenue     DECIMAL(12, 2) NOT NULL CHECK (revenue > 0)
);
