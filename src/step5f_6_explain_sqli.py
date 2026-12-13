import time
import duckdb
from sqlalchemy import create_engine, text

DB_FILE = "kinoteatr.duckdb"
con = duckdb.connect(DB_FILE)
q_sql = open("queries/05e_scd2_vs_scd1.sql", encoding="utf-8").read()

def bench(query, runs=5):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        con.execute(query).fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return sum(times) / len(times)

# 1. İndeksdən ƏVVƏL
con.execute("DROP INDEX IF EXISTS idx_fact_viewer;")
con.execute("DROP INDEX IF EXISTS idx_viewer_person;")
t_before = bench(q_sql)
plan_before = con.execute(f"EXPLAIN ANALYZE {q_sql}").fetchall()[0][1]

# 2. İndeksdən SONRA
con.execute(open("queries/05f_indexes.sql", encoding="utf-8").read())
t_after = bench(q_sql)
plan_after = con.execute(f"EXPLAIN ANALYZE {q_sql}").fetchall()[0][1]

print("=== TAPŞIRIQ 5(f): EXPLAIN ANALYZE (İndeksdən əvvəl vs sonra) ===")
print(f"5(e) sorğusu orta vaxt (5 icra) -> İndeksdən əvvəl: {t_before:.2f} ms | İndeksdən sonra: {t_after:.2f} ms")
print("\n--- İndeksdən ƏVVƏL (ilk 8 sətir) ---")
print("\n".join(plan_before.splitlines()[:8]))
print("\n--- İndeksdən SONRA (ilk 8 sətir) ---")
print("\n".join(plan_after.splitlines()[:8]))

con.close()

# 3. TAPŞIRIQ 6: SQL INJECTION NÜMAYİŞİ (Lokal test bazasında)
engine = create_engine(f"duckdb:///{DB_FILE}")
payload = "' OR '1'='1"

def search_branch_vulnerable(conn, user_input):
    # ZƏİF: sətir birləşdirmə (string concatenation)
    unsafe_sql = f"SELECT branch_sk, branch_name FROM dim_branch WHERE branch_name = '{user_input}'"
    return conn.execute(text(unsafe_sql)).fetchall()

def search_branch_safe(conn, user_input):
    # TƏHLÜKƏSİZ: parametrli sorğu (parameterized query)
    safe_sql = text("SELECT branch_sk, branch_name FROM dim_branch WHERE branch_name = :branch")
    return conn.execute(safe_sql, {"branch": user_input}).fetchall()

print("\n=== TAPŞIRIQ 6: SQL INJECTION (Lokal bazada) ===")
with engine.connect() as conn:
    print(f"Normal giriş ('Yasamal')      -> {search_branch_safe(conn, 'Yasamal')}")
    print(f"Hücum girişi (\"{payload}\"):")
    print(f"  [ZƏİF - sətir birləşdirmə]  -> {search_branch_vulnerable(conn, payload)}  <-- Bütün filiallar sızdı!")
    print(f"  [TƏHLÜKƏSİZ - parametrli]   -> {search_branch_safe(conn, payload)}  <-- Injection bloklandı (0 sətir)")
