-- 5(d): Heç vaxt bileti satılmamış (istifadə olunmamış) filmlər (anti-join)
SELECT fm.film_sk, fm.title, fm.category, fm.price
FROM dim_film fm
LEFT JOIN fact_tickets f ON fm.film_sk = f.film_sk
WHERE f.film_sk IS NULL;
