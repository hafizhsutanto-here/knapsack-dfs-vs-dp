# Benchmark 0/1 Knapsack — Rekursif DFS vs Iteratif DP

Tugas Besar Mata Kuliah **Analisis Kompleksitas Algoritma (AKA)** — Telkom University.  
Membandingkan performa empiris ($T(n)$ dan $C(n)$) serta kompleksitas teoritis dua pendekatan penyelesaian masalah **0/1 Knapsack** pada dataset yang identik:

1. **Rekursif:** Depth-First Search (DFS) Backtracking dengan *pruning*
2. **Iteratif:** Dynamic Programming (Bottom-Up Tabulation)

---

## Anggota Kelompok 6

| Nama | NIM |
| :--- | :--- |
| Meisya Zaskia Mentariyosda | `108102500043` |
| Abdul Aziz | `108102500012` |
| Muhammad Hafizh Basita Sutanto | `108102500022` |

**Dosen Pengampu:** Faisal Zaidan Pradana, S.Aktr., M.Si.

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

---

## Slide Presentasi
* [Figma Slides — Tugas Besar AKA Kelompok 6](https://www.figma.com/slides/G2sybFuahDq50iEuStEQZC)
