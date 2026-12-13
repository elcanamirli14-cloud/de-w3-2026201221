# Həftə 3 — Hesabat: Ulduz Sxemi və Analitik SQL

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`) | **Qrup:** M656a
**Domen:** `kinoteatr` (`tamaşaçı`, `film`, `bilet`) | **Filiallar:** `Binəqədi`, `Səbail`, `Yasamal`

## 1. Domen və Dənəvərlik (Grain)
Kinoteatr şəbəkəsinin 3 filialında 800 tamaşaçı 300 filmə bilet alır. `fact_tickets` cədvəlində hər sətir bir bilet satışı hadisəsidir (`event_id`).

## 2. Ulduz Sxemi
Əl ilə çəkilmiş sxem: `screenshots/star_schema.jpg`

```mermaid
erDiagram
    dim_date ||--o{ fact_tickets : date_key
    dim_branch ||--o{ fact_tickets : branch_sk
    dim_film ||--o{ fact_tickets : film_sk
    dim_viewer ||--o{ fact_tickets : viewer_sk
```

## 3. Sətir Sayları (SQLAlchemy + DuckDB)
* `dim_date`: 365 | `dim_branch`: 3 | `dim_film`: 300 | `dim_viewer`: 852 (+52 SCD 2) | `fact_tickets`: 25,000

## 4. SCD Tip 2 (`tamaşaçı_203`, person_id=203)
* SK=203: Səbail, premium (2026-01-01..2026-05-31)
* SK=802: Yasamal, standart (2026-06-01..2026-07-31)
* SK=826: Binəqədi, premium (2026-08-01..9999-12-31, current)

## 5. Analitik Sorğular (05a–05f)
* **5(a) CTE:** Binəqədi 1-ci ay 734 bilet (41,624.98).
* **5(b) Top-3 (`DENSE_RANK`+`QUALIFY`):** 1-ci ay: film_113 (1,342.73), film_220 (1,276.87), film_169 (1,131.19).
* **5(c) `LAG`:** Binəqədi 2-ci ay +2.02%, 3-cü ay +2.76%.
* **5(d) Anti-join:** 0 istifadə olunmamış film.
* **5(e) SCD 2 vs SCD 1:** Binəqədi 455,980.93 vs 461,084.15 (+5,103.22); Səbail 469,352.25 vs 473,026.79 (+3,674.54); Yasamal 472,570.66 vs 463,792.90 (-8,777.76).
* **5(f) `EXPLAIN ANALYZE`:** İndeksdən əvvəl 5.89 ms, sonra 4.66 ms.

## 6. SQL Injection və Məsləhətlər
* Zəif sətir birləşdirmə 3 filialı sızdırdı; parametrli `:branch` sorğusu blokladı.
* Mermaid `erDiagram`, `dim_date` üçün `range()`, DuckDB `QUALIFY` və SCD 1 vs SCD 2 müqayisəsi tətbiq edildi.
