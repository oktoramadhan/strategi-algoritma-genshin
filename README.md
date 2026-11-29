# Perbandingan Strategi Brute Force, Greedy, Runut-balik, dan Branch & Bound dalam Penyusunan Tim Karakter Optimal pada Game Genshin Impact

Judul artikel ilmiah dari proyek ini. Repositori ini berisi kode percobaan dan demo web-nya.

Repositori: https://github.com/oktoramadhan/strategi-algoritma-genshin

## Masalahnya

Dalam Genshin Impact, pemain memilih 4 karakter untuk satu tim dari 123 karakter yang ada, sehingga ada 9.078.630 kombinasi. Tiap karakter punya nilai (IKT, dari statistik ATK, HP, dan DEF level 90).

- **Batas jumlah karakter bintang 5 per tim.** Tim boleh berisi paling banyak 2 karakter bintang 5 (karakter langka). Ini batas *jumlah* karakter langka dalam satu tim, bukan rentang bintang.
- **Bonus elemen.** Tim mendapat bonus β untuk setiap elemen yang punya 2 anggota atau lebih. Di game, efek ini disebut Elemental Resonance.
- **Ukuran tim.** Di game, tim selalu berisi 4 karakter. Percobaan dengan k = 2 sampai 6 hanya uji skalabilitas hipotetis.

Pertanyaannya: tim mana yang punya skor tertinggi, dan strategi algoritma mana yang menemukannya dengan kerja paling sedikit? Empat strategi dari materi kuliah Strategi Algoritma dibandingkan: Brute Force, Greedy, Runut-balik, dan Branch & Bound.

## Cara menggunakan

### Tanpa codebase (hanya demo web)

Tidak ada yang perlu dipasang. Unduh `demo_tim_genshin.html`, lalu buka dengan browser (klik dua kali). Atur parameter di panel kiri, pilih algoritma, dan tekan **Jalankan**.

### Dengan codebase

Pilih salah satu: pip (opsi A) atau uv (opsi B).

#### Opsi A: pip

Kebutuhan: Python 3.9 atau lebih baru.

```bash
# 1. Salin proyek dan masuk ke foldernya
cd strategi-algoritma-genshin

# 2. Buat lingkungan virtual
python3 -m venv .venv            # Windows: python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Pasang dependensi dari requirements.txt
pip install -r requirements.txt

# 4. Jalankan percobaan, lalu buat grafik
python run_all.py                # hasil ke results.json (beberapa menit)
python figs.py                   # grafik ke fig_t1.png, fig_t2.png, fig_t3.png
```

#### Opsi B: uv

Kebutuhan: [uv](https://docs.astral.sh/uv/). Python 3.14 akan diunduh otomatis oleh uv jika belum ada.

```bash
# 1. Salin proyek dan masuk ke foldernya
cd strategi-algoritma-genshin

# 2. Buat lingkungan virtual dan pasang dependensi
uv venv
uv pip install -r requirements.txt

# 3. Jalankan percobaan, lalu buat grafik
uv run python run_all.py         # hasil ke results.json (beberapa menit)
uv run python figs.py            # grafik ke fig_t1.png, fig_t2.png, fig_t3.png
```

Hanya untuk membuat ulang tangkapan layar demo (`fig_demo.png`). Jika memakai uv, awali kedua perintah dengan `uv run`.

```bash
playwright install chromium
python screenshot_demo.py
```
