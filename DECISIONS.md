# Qərar Jurnalı (DECISIONS.md)

**Tələbə:** Elcan Əmirli | **ID:** M2026201221 (`2026201221`)

1. **Dənəvərlik (Grain):** Hər sətir bir bilet satışı (`event_id`) seçildi; günlük aqreqasiya rədd edildi ki, bütün pəncərə və SCD 2 sorğuları işləsin.
2. **Surroqat açarlar (`_sk`):** SCD Tip 2 zamanı `person_id` təkrarlandığı üçün (`tamaşaçı_203` üçün 3 versiya) unikal `_sk` açarları seçildi.
3. **SCD Tip 2 (`dim_viewer`):** `valid_from`, `valid_to`, `is_current` ilə tarixçə saxlanıldı; SCD Tip 1 keçmiş gəliri cari filiala yazaraq 8,777.76 AZN təhrif yaradırdı.
4. **`DENSE_RANK()` + `QUALIFY`:** Bərabər gəlirli filmlərdə sıra atlanmasın deyə `RANK()` və `ROW_NUMBER()` əvəzinə `DENSE_RANK()` seçildi.
