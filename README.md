# FractalPix
Generator pola fraktal pixel-art — Proyek Akhir Grafika Komputer Kelompok 7, Universitas Jember.

## Setup
1. Instal Python 3.13 (pygame belum mendukung 3.14).
2. Buat venv: `py -3.13 -m venv .venv`
3. Aktifkan: `.venv\Scripts\activate`
   - Kalau muncul error *execution policy*, jalankan sekali:
     `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
4. Instal library: `pip install -r requirements.txt`
5. Jalankan: `python main.py`

## Pembagian file
| File | Penanggung jawab |
|---|---|
| main.py | Atha |
| config.py | Disepakati bersama |
| pixel_grid.py, bresenham.py | Robby |
| transform.py, fractal_tree.py | Bima |
| sierpinski.py, tests/ | Kavin |
| ui.py | Tristan |

Aturan: hanya edit file milik sendiri. Perubahan pada config.py harus disepakati bersama.

## Kesepakatan tim
- Grid: 160 × 120 piksel logis
- Sistem koordinat: (0,0) di kiri atas, sumbu y ke bawah
- Kedalaman: Tree 0–12, Sierpinski 0–7
- Sudut cabang: 0–90°
- Ukuran pola: 50–150%
- Ukuran piksel: 2–10 px
- Nilai awal: Fractal Tree, kedalaman 7, sudut 25°, ukuran 100%, piksel 5 px
- Bresenham: menerima titik awal dan akhir (bilangan bulat), mengembalikan daftar koordinat piksel
- Generator: (diisi setelah rapat — menghasilkan daftar garis atau langsung menulis ke grid)