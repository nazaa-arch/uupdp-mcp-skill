# Catatan Mutation Testing Sampel (`v1.0.0`)

- **Tanggal:** 2026-12-20
- **Modul inti yang diuji:** `uupdp_mcp/pii.py`
- **Jumlah mutan sampel:** 10 mutan batas/operator/logika (`M1`–`M10`)
- **Cakupan branch total paket:** 97.05% (gerbang CI ≥ 85%)

## Hasil Awal vs Setelah Penguatan Test

- **Putaran 1 (sebelum penguatan test):** **8 / 10 terbunuh (80.0%)**
  - Mutan bertahan: `M4` (offset tanggal lahir perempuan `40 -> 30`) dan `M10` (urutan redaksi `reverse=True -> reverse=False`).
- **Tindakan perbaikan test (`tests/test_pii.py`):**
  - Tambahkan uji batas tanggal lahir perempuan `71` (`31 + 40`) dan `72` (tidak valid).
  - Tambahkan uji kesetaraan string eksak untuk redaksi multi-span (`NIK` + `PHONE_ID`) untuk memastikan indeks penggantian dari kanan ke kiri tidak merusak offset.
- **Putaran 2 (setelah penguatan test):** **10 / 10 terbunuh (100.0%)**

## Daftar Mutan Sampel (`uupdp_mcp/pii.py`)

| ID | Mutasi | Putaran 1 | Putaran 2 |
|---|---|---|---|
| M1 | `len(value) != 16` → `!= 15` | KILLED | KILLED |
| M2 | `province not in VALID_PROVINCE_CODES` → `in` | KILLED | KILLED |
| M3 | `value[12:16] == "0000"` → `== "9999"` | KILLED | KILLED |
| M4 | `raw_day - 40` → `raw_day - 30` | SURVIVED | KILLED |
| M5 | `month > 12` → `month > 13` | KILLED | KILLED |
| M6 | `day <= max_day` → `day < max_day` | KILLED | KILLED |
| M7 | `year_two % 4 == 0` → `% 4 == 1` | KILLED | KILLED |
| M8 | `len(digits) == 16` → `== 15` | KILLED | KILLED |
| M9 | `strict_nik` → `not strict_nik` | KILLED | KILLED |
| M10 | `reverse=True` → `reverse=False` | SURVIVED | KILLED |

> Catatan lingkungan: `mutmut` v2/v3 bergantung pada `os.fork()` (POSIX) sehingga pada host Windows pengujian mutasi sampel dijalankan dengan harness mutasi deterministik setara terhadap `uupdp_mcp/pii.py`.
