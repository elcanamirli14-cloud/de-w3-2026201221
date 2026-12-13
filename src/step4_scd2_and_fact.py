import csv
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from step3_load import main as load_dimensions, SID, DOM, DB_URL

def main():
    # Təkrar icra edilə bilməsi üçün əvvəl ilkin ölçüləri sıfırdan yüklə
    load_dimensions()
    engine = create_engine(DB_URL)

    with engine.begin() as conn:
        # 1. changes faylını tarixə görə sıralayıb SCD Tip 2 tətbiq et
        with open(f"{DOM}_changes_{SID}.csv", encoding="utf-8") as f:
            changes = sorted(csv.DictReader(f), key=lambda r: r["changed_at"])

        max_sk = conn.execute(text("SELECT MAX(viewer_sk) FROM dim_viewer")).scalar()
        applied = 0

        for r in changes:
            pid = int(r["person_id"])
            new_br, new_pl = r["new_branch"], r["new_plan"]
            chg_dt = datetime.strptime(r["changed_at"], "%Y-%m-%d").date()

            curr = conn.execute(text("""
                SELECT viewer_sk, name, branch, plan, valid_from
                FROM dim_viewer
                WHERE person_id = :pid AND is_current = TRUE
            """), {"pid": pid}).fetchone()

            if not curr:
                continue
            sk_old, name, old_br, old_pl, v_from = curr

            # Eyni filial və plan gələrsə yeni versiyaya ehtiyac yoxdur
            if old_br == new_br and old_pl == new_pl:
                continue

            if chg_dt <= v_from:
                # Eyni tarixdə ikinci dəyişiklik olarsa cari versiyanı yenilə
                conn.execute(text("""
                    UPDATE dim_viewer SET branch = :br, plan = :pl WHERE viewer_sk = :sk
                """), {"br": new_br, "pl": new_pl, "sk": sk_old})
            else:
                prev_day = (chg_dt - timedelta(days=1)).isoformat()
                conn.execute(text("""
                    UPDATE dim_viewer
                    SET valid_to = :v_to, is_current = FALSE
                    WHERE viewer_sk = :sk
                """), {"v_to": prev_day, "sk": sk_old})

                max_sk += 1
                conn.execute(text("""
                    INSERT INTO dim_viewer
                        (viewer_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
                    VALUES (:sk, :pid, :name, :br, :pl, :v_from, '9999-12-31', TRUE)
                """), {
                    "sk": max_sk, "pid": pid, "name": name,
                    "br": new_br, "pl": new_pl, "v_from": chg_dt.isoformat()
                })
                applied += 1

        # 2. fact_tickets cədvəlini yüklə (tarixi viewer_sk ilə uyğunlaşdıraraq)
        branch_map = {
            name: sk for sk, name in conn.execute(text("SELECT branch_sk, branch_name FROM dim_branch")).fetchall()
        }
        film_price = {
            sk: float(price) for sk, price in conn.execute(text("SELECT film_sk, price FROM dim_film")).fetchall()
        }
        viewer_hist = {}
        for sk, pid, vf, vt in conn.execute(
            text("SELECT viewer_sk, person_id, valid_from, valid_to FROM dim_viewer")
        ).fetchall():
            viewer_hist.setdefault(pid, []).append((sk, vf, vt))

        fact_rows = []
        with open(f"{DOM}_events_{SID}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ev_dt = datetime.strptime(r["event_date"], "%Y-%m-%d").date()
                pid = int(r["person_id"])
                f_sk = int(r["item_id"])
                qty = int(r["quantity"])

                v_sk = next(
                    (sk for sk, vf, vt in viewer_hist[pid] if vf <= ev_dt <= vt),
                    viewer_hist[pid][0][0],
                )
                fact_rows.append({
                    "eid": int(r["event_id"]),
                    "dk": int(r["event_date"].replace("-", "")),
                    "v_sk": v_sk,
                    "f_sk": f_sk,
                    "b_sk": branch_map[r["branch"]],
                    "qty": qty,
                    "rev": round(qty * film_price[f_sk], 2),
                })

        conn.execute(text("""
            INSERT INTO fact_tickets (event_id, date_key, viewer_sk, film_sk, branch_sk, quantity, revenue)
            VALUES (:eid, :dk, :v_sk, :f_sk, :b_sk, :qty, :rev)
        """), fact_rows)

        print(f"\n=== ADDIM 4: SCD TİP 2 (+{applied} yeni versiya) VƏ FACT YÜKLƏNDİ ===")
        for tbl in ["dim_date", "dim_branch", "dim_film", "dim_viewer", "fact_tickets"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"  {tbl:<13}: {cnt:,} sətir")

        print("\n=== ƏN ÇOX DƏYİŞİKLİK OLAN TAMAŞAÇININ BÜTÜN VERSİYALARI ===")
        q_sql = open("queries/04_scd2_top_viewer.sql", encoding="utf-8").read()
        for row in conn.execute(text(q_sql)).fetchall():
            print(f"  SK={row[0]:<4} | person_id={row[1]:<3} | {row[2]:<12} | {row[3]:<8} | {row[4]:<8} | {row[5]} -> {row[6]} | current={row[7]}")

if __name__ == "__main__":
    main()
