# FractalPix

Generator pola fraktal berbasis pixel-art menggunakan algoritma rekursif dan rasterisasi Bresenham.
Proyek Akhir Grafika Komputer — Kelompok 7, Fakultas Ilmu Komputer, Universitas Jember.

## Anggota Kelompok

| Nama | NIM 
|---|---|
| Robby Ibrahimovic Wibowo | 252410103020
| Bima Tri Kurniawan | 252410103028 
| Achmad Kavin Rabbani | 252410103029
| Tristan Tsurayyaa Mumtaaz | 252410103030
| Dinar Atha Dwi Novelian | 252410103056 

## Fitur

- Tiga pola fraktal: **Fractal Tree**, **Sierpinski Triangle**, **Sierpinski Carpet**
- Pengaturan kedalaman rekursi, sudut cabang (khusus Fractal Tree), ukuran pola, dan ukuran piksel
- Batas ukuran pola menyesuaikan fraktal dan kanvas agar gambar tidak terpotong
- Pilihan warna pola dan warna latar
- Tombol Generate, Reset, dan Export PNG
- Tampilan rumus fraktal sesuai pola yang dipilih
- Status bar berisi informasi render

## Setup

1. Instal **Python 3.13**. Jangan pakai 3.14, karena pygame belum mendukung versi itu.
2. Clone repository:
   ```
   git clone https://github.com/USERNAME/fractalpix.git
   cd fractalpix
   ```
3. Buat virtual environment:
   ```
   py -3.13 -m venv .venv
   ```
4. Aktifkan virtual environment:
   ```
   .venv\Scripts\activate
   ```
   Kalau muncul error *running scripts is disabled*, jalankan sekali perintah berikut, ketik `Y`, lalu ulangi langkah 4:
   ```
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
5. Instal library:
   ```
   pip install -r requirements.txt
   ```
6. Pindah ke branch masing-masing (contoh untuk Robby):
   ```
   git switch robby
   ```
7. Jalankan aplikasi:
   ```
   python main.py
   ```

Pastikan tulisan `(.venv)` muncul di terminal sebelum menginstal library atau menjalankan program.

## Struktur Proyek dan Pembagian File

| File | Isi | Penanggung Jawab |
|---|---|---|
| `main.py` | Menjalankan aplikasi dan menggabungkan semua modul, termasuk export PNG | Atha |
| `config.py` | Konstanta dan kesepakatan bersama | Bersama |
| `formula_popup.py` | Menampilkan rumus fraktal yang dipilih | — |
| `pixel_grid.py` | Grid piksel dan tampilan kanvas | Robby |
| `bresenham.py` | Rasterisasi garis untuk semua arah | Robby |
| `transform.py` | Translasi, rotasi, dan skala | Bima |
| `fractal_tree.py` | Generator Fractal Tree | Bima |
| `sierpinski_triangle.py` | Generator Sierpinski Triangle | Atha |
| `sierpinski_carpet.py` | Generator Sierpinski Carpet | Tristan |
| `ui.py` | Panel kontrol, slider, tombol, dropdown, palet warna, status bar | Kavin |
| `tests/` | Pengujian Bresenham dan jumlah garis | Bersama |
| `prototype/` | Prototipe awal, hanya sebagai referensi | — |

## Alur Sistem

```
Panel (parameter) → Generator (daftar garis) → Pembulatan koordinat
→ Bresenham (daftar piksel) → Grid piksel → Kanvas → Export PNG
```


## Alur Kerja Git

### Aturan
- Setiap orang bekerja di **branch sendiri** dan **hanya mengedit file miliknya**.
- Perubahan `config.py` harus dibahas dulu di grup.
- Jangan push langsung ke `main`. Semua penggabungan lewat Pull Request.

### Setelah Mengerjakan Sesuatu
```
git add .
git commit -m "keterangan singkat perubahan"
git push
```

### Mengambil Perubahan Terbaru dari `main`
Jalankan di branch sendiri:
```
git pull origin main
```

### Menggabungkan ke `main`
1. Buka repository di GitHub.
2. Klik **Compare & pull request**.
3. Pastikan arahnya **dari branch sendiri ke `main`**.
4. Tulis keterangan singkat, lalu klik **Create pull request**.
5. Atha memeriksa dan menggabungkan (merge).

## Teknologi

- Python 3.13
- Pygame 2.6.1
- Visual Studio Code
- Git dan GitHub
