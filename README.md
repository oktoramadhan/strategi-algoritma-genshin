# Perbandingan Strategi Brute Force, Greedy, Runut-balik, dan Branch & Bound dalam Penyusunan Tim Karakter Optimal pada Game Genshin Impact

Judul artikel ilmiah dari proyek ini. Repositori ini berisi kode percobaan dan demo web-nya.

Repositori: https://github.com/oktoramadhan/strategi-algoritma-genshin

## Masalahnya

Dalam Genshin Impact, pemain memilih 4 karakter untuk satu tim dari 123 karakter yang ada, sehingga ada 9.078.630 kombinasi. Tiap karakter punya nilai (IKT, dari statistik ATK, HP, dan DEF level 90).

- **Batas jumlah karakter bintang 5 per tim.** Tim boleh berisi paling banyak 2 karakter bintang 5 (karakter langka). Ini batas *jumlah* karakter langka dalam satu tim, bukan rentang bintang.
- **Bonus elemen.** Tim mendapat bonus β untuk setiap elemen yang punya 2 anggota atau lebih. Di game, efek ini disebut Elemental Resonance.
- **Ukuran tim.** Di game, tim selalu berisi 4 karakter. Karena itu ukuran tim dikunci 4 di kode, demo, dan makalah.

Pertanyaannya: tim mana yang punya skor tertinggi, dan strategi algoritma mana yang menemukannya dengan kerja paling sedikit? Empat strategi dari materi kuliah Strategi Algoritma dibandingkan: Brute Force, Greedy, Runut-balik, dan Branch & Bound.

## Cara menggunakan

### Tanpa codebase (hanya demo web)

Tidak ada yang perlu dipasang. Unduh `demo_tim_genshin.html`, lalu buka dengan browser (klik dua kali). Atur parameter di panel kiri, pilih algoritma, dan tekan **Jalankan**.

Ukuran tim *k* tetap 4 (ditampilkan sebagai angka dan tidak bisa diubah), sedangkan *M* diatur dari 0 sampai 4. Pengaturan bawaan sama dengan pengaturan paper: n = 123, k = 4, M = 2, β = 0,10, tanpa syarat apa pun.

Di bawah parameter ada bagian **Syarat komposisi (opsional)** yang tertutup secara bawaan; klik judulnya untuk membukanya. Semua syarat boleh dikosongkan, dan bila kosong hasilnya sama dengan pengaturan paper. Syarat berlaku pada tim penuh empat karakter:

1. **Wajib elemen**: sampai dua baris (elemen dan jumlah minimal N), tim memuat minimal N karakter elemen itu. Elemen harus berbeda dan total N paling banyak 4, misalnya 2 Pyro dan 2 Electro untuk tim berkomposisi dua elemen.
2. **Bonus elemen minimal**: R(T) ≥ r dengan r = 0 sampai 2.
3. **Kunci karakter**: maksimal 3 karakter yang pasti masuk tim. Karakter terkunci menjadi bagian awal tim, dan pencarian dilakukan atas sisa slot (k′ = 4 − jumlah karakter terkunci). Skor, batas *M*, syarat elemen, dan R(T) dihitung atas tim penuh.
4. **Larang**: karakter tertentu dan/atau seluruh elemen dikeluarkan dari pencarian.

Karakter terkunci selalu masuk kumpulan (juga pada subset acak), sedangkan karakter dan elemen terlarang dikeluarkan setelah subset acak diambil; ukuran kumpulan efektif ditampilkan di panel. Bila syarat saling bertabrakan (misalnya karakter dikunci sekaligus dilarang), demo menampilkan pesan dan tidak menjalankan pencarian. Syarat yang aktif diringkas di atas tabel hasil. Tombol **Reset syarat** mengosongkan semua syarat, dan **Pakai pengaturan paper** mengembalikan semua parameter sekaligus mengosongkan syarat.

Brute Force, Runut-balik, dan Branch & Bound tetap menemukan tim optimal di antara tim yang memenuhi semua syarat. Greedy tidak menjamin menemukan tim yang layak, terutama untuk syarat bonus elemen minimal; jika gagal, demo menyatakannya. Bila tidak ada tim yang memenuhi syarat, demo menampilkan pesan kosong.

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
python figs.py                   # grafik ke fig_t1.png dan fig_t2.png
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
uv run python figs.py            # grafik ke fig_t1.png dan fig_t2.png
```

#### Syarat opsional pada kode Python (tidak mengubah percobaan)

`algos.py` menerima syarat opsional pada `Prob` (`fixed`, `req`, `rmin`) dan fungsi bantu `make_problem` yang membentuk kumpulan seperti demo. Nilai bawaan semuanya kosong, sehingga `run_all.py` dan `results.json` tidak berubah. Fungsi algoritma tetap berparameter *k*.

Hanya untuk membuat ulang tangkapan layar demo (`fig_demo.png`). Jika memakai uv, awali kedua perintah dengan `uv run`.

```bash
playwright install chromium
python screenshot_demo.py
```

## Uji syarat komposisi opsional

`uji_syarat.py` membandingkan Brute Force, Runut-balik, Branch & Bound, dan Greedy dengan pemeriksa terpisah pada 440 kasus acak (kumpulan 20 sampai 40 karakter) dan 4 kasus data lengkap. `uji_demo_js.py` membandingkan demo web dengan `algos.py` pada 137 kasus lewat kontrol demo yang sebenarnya (perlu `python -m playwright install chromium`).

```bash
python uji_syarat.py
python uji_demo_js.py
```
