# Benchmark 0/1 Knapsack — Rekursif DFS vs Iteratif DP

Tugas Besar Mata Kuliah **Analisis Kompleksitas Algoritma (AKA)** — Program Studi **Sains Data**, Semester 3, **Universitas Telkom Surabaya** (2026).  
Studi kasus: **Multiverse Decision Problem (0/1 Knapsack)** — membandingkan performa empiris ($T(n)$ dan $C(n)$) serta kompleksitas teoritis dua pendekatan penyelesaian masalah **0/1 Knapsack** pada dataset yang identik:

1. **Rekursif:** Depth-First Search (DFS) Backtracking dengan *pruning*
2. **Iteratif:** Dynamic Programming (Bottom-Up Tabulation)

---

## Anggota Kelompok 6

| No | Nama | NIM |
| :---: | :--- | :--- |
| 1 | Muhammad Hafizh Basita Sutanto | `108102500022` |
| 2 | Abdul Aziz | `108102500012` |
| 3 | Meisya Zaskia Mentariyosda | `108102500043` |

**Dosen Pengampu:** Faisal Zaidan Pradana, S.Aktr., M.Si.

---

## Studi Kasus & Pemetaan 0/1 Knapsack

Proyek ini memodelkan **Multiverse Decision Problem** — terinspirasi dari *Avengers: Infinity War* (Doctor Strange menelusuri 14.000.605 kemungkinan masa depan untuk mencari satu jalur kemenangan) dan *Avengers: Endgame* (membagi persediaan *Pym Particle* yang terbatas ke berbagai misi *Time Heist* dengan kapasitas maksimal $W = 10n$).

### Alasan Pemilihan Studi Kasus
Masalah **0/1 Knapsack** secara matematis bersifat abstrak (memilih himpunan bagian optimal di bawah batas kapasitas). Analogi *Multiverse Decision Problem* dipilih agar dua pendekatan algoritmanya langsung terbayang secara intuitif (tercermin dari penamaan fungsi `strange_dfs_backtracking` dan `friday_iterative_dp` di `algoritma.py`):
1. **Doctor Strange — Rekursif DFS ($2^n$):** Seperti Doctor Strange yang menelusuri jutaan cabang kemungkinan (*timeline*) satu per satu, **DFS Backtracking** menelusuri pohon keputusan biner (*ambil* atau *lewati*) secara rekursif.
2. **F.R.I.D.A.Y. — Iteratif DP ($n \cdot W$):** Seperti AI **F.R.I.D.A.Y.** milik Tony Stark yang menganalisis pola secara sistematis dan terstruktur tanpa menebak-nebak ulang, **DP Tabulation** mengisi tabel sub-masalah secara *bottom-up* dengan batas kapasitas *Pym Particle* ($W = 10n$).

**Cuplikan Video Referensi (YouTube):**
* [Doctor Strange (DFS) — 14,000,605 Possible Futures (*Avengers: Infinity War*)](https://www.youtube.com/results?search_query=Doctor+Strange+Sees+14000605+possible+futures+Avengers+Infinity+War)
* [F.R.I.D.A.Y. (DP) — "Analyze His Fight Pattern" (*Captain America: Civil War*)](https://www.youtube.com/results?search_query=FRIDAY+analyze+his+fight+pattern+Civil+War)
* [Time Heist & Pym Particles (Kapasitas $W$) — (*Avengers: Endgame*)](https://www.youtube.com/results?search_query=Avengers+Endgame+Time+Heist+Pym+Particles+one+round+trip+each)

| Istilah Studi Kasus (Multiverse) | Variabel 0/1 Knapsack | Keterangan |
| :--- | :--- | :--- |
| Misi / cabang *timeline* | Item ($i = 1, 2, \dots, n$) | Pilihan biner: diambil ($x_i = 1$) atau dilewati ($x_i = 0$) |
| *Pym Particle* yang dipakai | Biaya / Bobot ($c_i$) | Mengurangi sisa kapasitas yang tersedia |
| Kontribusi bagi kemenangan | Nilai / Profit ($v_i$) | Ingin dimaksimalkan |
| Total *Pym Particle* tersedia | Kapasitas ($W = 10n$) | Batas maksimum total biaya yang diperbolehkan |

**Skenario Pengujian:**
* **Balanced (Kasus Rata-rata):** Biaya dan nilai dibangkitkan acak; sebagian cabang DFS dipangkas oleh *pruning*.
* **Best-Case:** Semua biaya $c_i > W$; DFS langsung memangkas cabang (*pruning*) sehingga hanya mengunjungi $2n + 1$ simpul ($\Omega(n)$), sedangkan DP tetap $\Theta(n \cdot W)$.
* **Worst-Case:** Total seluruh biaya $\le W$; tidak ada cabang yang bisa dipangkas sehingga DFS mengeksplorasi pohon penuh $2^{n+1} - 1$ simpul ($O(2^n)$).

---

## Rumus & Kompleksitas Algoritma

Misalkan terdapat $n$ item dengan biaya $c_i$ dan nilai $v_i$, serta kapasitas maksimal $W$:

### 1. Rekursif — DFS Backtracking
$$
f(i, w) = \begin{cases}
-\infty & \text{jika } w > W \text{ (pruned)} \\
0 & \text{jika } i = n \text{ dan } w \le W \\
\max\big(f(i + 1, w + c_i) + v_i,\; f(i + 1, w)\big) & \text{jika } i < n \text{ dan } w \le W
\end{cases}
$$
* **Worst-Case:** $O(2^n)$ — $C(n) = 2^{n+1} - 1$ simpul
* **Best-Case:** $\Omega(n)$ — cabang langsung di-*prune* di awal ($c_i > W$)
* **Ruang:** $O(n)$ untuk *call stack* rekursi

### 2. Iteratif — Dynamic Programming (Tabulation)
$$
\text{dp}[i][w] = \begin{cases}
\text{dp}[i - 1][w] & \text{jika } c_{i-1} > w \\
\max\big(v_{i-1} + \text{dp}[i - 1][w - c_{i-1}],\; \text{dp}[i - 1][w]\big) & \text{jika } c_{i-1} \le w
\end{cases}
$$
* **Best / Balanced / Worst-Case:** $\Theta(n \cdot W)$ stabil ($C(n, W) = n \times W$ iterasi)
* **Ruang:** $O(n \cdot W)$ untuk tabel 2D

---

## Struktur Proyek

```text
TUBES/
├── algoritma.py        # Implementasi DFS Backtracking, Iterative DP, & generator skenario
├── benchmark.py        # Pengukuran T(n) (nanodetik), C(n), validasi hasil, & ekspor CSV
├── visualisasi.py      # Generator dashboard HTML interaktif + Export PNG
├── main.py             # Antarmuka CLI interaktif (Menu 1–6)
├── test_algoritma.py   # Unit test otomatis (unittest)
└── output/
    ├── benchmark_results.csv
    ├── stress_test_iterative.csv
    └── dashboard.html
```

---

## Persyaratan Sistem (Requirements)

* **Python 3.10+** (mendukung *type hints* modern `int | None`, `list[int]`).
* **Tanpa library eksternal** — seluruh modul hanya memakai Python Standard Library (lihat `requirements.txt`).
* **Browser modern** (Chrome, Edge, Firefox) untuk menampilkan `dashboard.html` dan fitur *Export PNG*.

---

## Cara Menjalankan

Pastikan **Python 3.10+** sudah terpasang (tanpa library eksternal tambahan):

```powershell
# 1. Jalankan program utama (CLI)
py main.py

# 2. Jalankan unit test validasi algoritma
python -m unittest test_algoritma.py -v
```

### Pilihan Menu di `main.py`
* **`[1]`** Uji Input Tunggal (pilih Rekursif / Iteratif / Keduanya + ukuran `n`)
* **`[2]`** Benchmark Suite & Tabel Perbandingan (`Best-Case`, `Balanced`, `Worst-Case`) + auto-buka grafik HTML *(dilengkapi pengaman untuk `n > 26` pada mode non-best-case)*
* **`[3]`** Buka Visualisasi Dashboard HTML (`http://127.0.0.1:<port>/dashboard.html`)
* **`[4]`** Stress Test Iteratif DP skala besar (`n = 50..1000`)
* **`[5]`** Input Custom Skenario secara manual (nama, biaya, dan nilai per item)
* **`[6]`** Preview Pohon Keputusan mini di terminal (`n <= 4`)

---

## Ringkasan Hasil Benchmark (`balanced`, $W = 10n$)

| $n$ | $W$ | Rekursif $T(n)$ | Iteratif $T(n)$ | Rekursif $C(n)$ | Iteratif $C(n)$ | Speedup |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 50 | 0.0138 ms | 0.0298 ms | 61 | 250 | 0.46x |
| 10 | 100 | 0.2762 ms | 0.1099 ms | 2,033 | 1,000 | 2.51x |
| 15 | 150 | 10.8872 ms | 0.3562 ms | 60,423 | 2,250 | 30.56x |
| 18 | 180 | 91.9726 ms | 0.5148 ms | 515,765 | 3,240 | 178.66x |
| 20 | 200 | 367.3075 ms | 0.5806 ms | 2,062,651 | 4,000 | 632.63x |
| 22 | 220 | 1384.5888 ms | 0.6148 ms | 8,367,341 | 4,840 | 2252.10x |
| 24 | 240 | 6822.2139 ms | 1.3428 ms | 33,481,493 | 5,760 | 5080.59x |

### Temuan Utama (Sesuai Laporan)
* **Kebenaran Hasil:** Nilai optimal dan daftar item terpilih antara DFS dan DP selalu identik (`5/5` unit test pada `test_algoritma.py` lulus).
* **Titik Temu (*Crossover Point*):** DP lebih lambat pada $n = 5$ (`0.46x`) karena overhead alokasi tabel $n \times W$, lalu mulai unggul antara $n = 5$ hingga $n = 10$ (`2.51x`), dan mencapai `5,080.59x` lebih cepat pada $n = 24$.
* **Ketelitian Pengukuran:** Pada $n$ kecil, waktu $T(n)$ dalam milidetik rentan terpengaruh kondisi sistem, sehingga jumlah langkah dasar $C(n)$ lebih konsisten sebagai tolok ukur perbandingan.
* **Trade-off Memori:** DP jauh lebih cepat pada $n$ besar namun memakai memori $O(n \cdot W)$ (*pseudo-polynomial*), sedangkan DFS hanya membutuhkan memori $O(n)$ untuk *call stack*.

---

## Slide Presentasi
* [Figma Slides — Tugas Besar AKA Kelompok 6](https://www.figma.com/slides/G2sybFuahDq50iEuStEQZC)
