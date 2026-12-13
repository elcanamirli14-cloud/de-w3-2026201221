import duckdb
import pandas as pd

con = duckdb.connect("kinoteatr.duckdb")

queries = [
    ("5(a) Filial x Ay (ilk 6 sətir)", "queries/05a_branch_monthly.sql", 6),
    ("5(b) Hər ayın Top-3 filmi (ilk 6 sətir)", "queries/05b_monthly_top3_films.sql", 6),
    ("5(c) Filial üzrə aylıq artım % - LAG (ilk 6 sətir)", "queries/05c_branch_mom_growth.sql", 6),
    ("5(d) Heç vaxt istifadə olunmamış filmlər (anti-join)", "queries/05d_unused_films.sql", 10),
    ("5(e) SCD 2 vs SCD 1 gəlir müqayisəsi", "queries/05e_scd2_vs_scd1.sql", 10),
]

for title, path, limit in queries:
    print(f"\n=== {title} ===")
    df = con.execute(open(path, encoding="utf-8").read()).df()
    if df.empty:
        print("Nəticə: 0 sətir (bütün 300 film ən azı 1 dəfə satılıb)")
    else:
        print(df.head(limit).to_string(index=False))
