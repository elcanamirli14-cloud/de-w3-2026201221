import csv
from sqlalchemy import create_engine, text

SID = "2026201221"
DOM = "kinoteatr"
DB_URL = "duckdb:///kinoteatr.duckdb"

def main():
    engine = create_engine(DB_URL)

    with engine.begin() as conn:
        # 1. DDL icra et (cədvəlləri sıfırdan qur)
        with open("schema.sql", "r", encoding="utf-8") as f:
            for stmt in f.read().split(";"):
                stmt = stmt.strip()
                if stmt:
                    conn.execute(text(stmt))

        # 2. dim_date tək sorğu ilə doldur (DuckDB range — Maraqlı məsləhət)
        conn.execute(text("""
            INSERT INTO dim_date (date_key, full_date, year, month, day, quarter, day_of_week)
            SELECT
                CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key,
                CAST(d AS DATE) AS full_date,
                EXTRACT(YEAR FROM d) AS year,
                EXTRACT(MONTH FROM d) AS month,
                EXTRACT(DAY FROM d) AS day,
                EXTRACT(QUARTER FROM d) AS quarter,
                EXTRACT(DOW FROM d) AS day_of_week
            FROM range(DATE '2026-01-01', DATE '2027-01-01', INTERVAL 1 DAY) t(d)
        """))

        # 3. dim_branch yüklə (parametrli)
        branches = set()
        with open(f"{DOM}_events_{SID}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                branches.add(r["branch"])
        branch_rows = [{"sk": i, "name": b} for i, b in enumerate(sorted(branches), start=1)]
        conn.execute(
            text("INSERT INTO dim_branch (branch_sk, branch_name) VALUES (:sk, :name)"),
            branch_rows,
        )

        # 4. dim_film yüklə (parametrli)
        with open(f"{DOM}_items_{SID}.csv", encoding="utf-8") as f:
            film_rows = [
                {
                    "sk": int(r["item_id"]),
                    "item_id": int(r["item_id"]),
                    "title": r["title"],
                    "category": r["category"],
                    "price": float(r["price"]),
                }
                for r in csv.DictReader(f)
            ]
        conn.execute(
            text("INSERT INTO dim_film (film_sk, item_id, title, category, price) VALUES (:sk, :item_id, :title, :category, :price)"),
            film_rows,
        )

        # 5. dim_viewer ilkin versiya (SCD 2 v1, parametrli)
        with open(f"{DOM}_people_{SID}.csv", encoding="utf-8") as f:
            viewer_rows = [
                {
                    "sk": int(r["person_id"]),
                    "pid": int(r["person_id"]),
                    "name": r["name"],
                    "branch": r["branch"],
                    "plan": r["plan"],
                    "v_from": "2026-01-01",
                    "v_to": "9999-12-31",
                    "is_curr": True,
                }
                for r in csv.DictReader(f)
            ]
        conn.execute(
            text("""
                INSERT INTO dim_viewer (viewer_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
                VALUES (:sk, :pid, :name, :branch, :plan, :v_from, :v_to, :is_curr)
            """),
            viewer_rows,
        )

        print("=== ADDIM 3: İLKİN ÖLÇÜ CƏDVƏLLƏRİ YÜKLƏNDİ ===")
        for tbl in ["dim_date", "dim_branch", "dim_film", "dim_viewer"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"  {tbl:<12}: {cnt:,} sətir")

if __name__ == "__main__":
    main()
