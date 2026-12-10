"""
main.py — Antarmuka Terminal (CLI) Benchmark 0/1 Knapsack
Perbandingan Rekursif (DFS Backtracking) vs Iteratif (Dynamic Programming)
"""

from __future__ import annotations
import os
import sys
from typing import Any

from algoritma import generate_scenario, trace_decision_tree
from benchmark import (
    DEFAULT_BENCHMARK_SIZES,
    DEFAULT_STRESS_SIZES,
    format_benchmark_table,
    format_stress_table,
    run_benchmark_suite,
    run_iterative_stress_test,
    run_single,
)
from visualisasi import generate_dashboard


if os.name == "nt":
    os.system("")

CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def _print_banner() -> None:
    print(f"{CYAN}{BOLD}")
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║            BENCHMARK 0/1 KNAPSACK — TUGAS BESAR AKA                  ║")
    print("║      Rekursif (DFS Backtracking) vs Iteratif (DP Tabulation)         ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")
    print(f"{RESET}")


def _ask_int(prompt: str, min_val: int = 0, default: int | None = None) -> int:
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            val = int(raw)
            if val < min_val:
                print(f"{RED}Masukkan bilangan bulat >= {min_val}.{RESET}")
                continue
            return val
        except ValueError:
            print(f"{RED}Input harus berupa angka bulat!{RESET}")


def _ask_algo_mode() -> str:
    print("\nPilih Pendekatan Algoritma:")
    print(f"  {GREEN}[1]{RESET} Rekursif  — DFS Backtracking")
    print(f"  {YELLOW}[2]{RESET} Iteratif  — Dynamic Programming (Bottom-Up)")
    print(f"  {CYAN}[3]{RESET} Keduanya  — Uji Banding Langsung")
    while True:
        c = input("Pilihan (1/2/3) [default 3]: ").strip() or "3"
        if c in ("1", "2", "3"):
            return {"1": "rekursif", "2": "iteratif", "3": "keduanya"}[c]
        print(f"{RED}Pilih 1, 2, atau 3.{RESET}")


def _ask_scenario_mode() -> str:
    print("\nPilih Skenario Kasus Uji:")
    print(f"  {CYAN}[1]{RESET} Balanced   — Kasus rata-rata (biaya & nilai acak)")
    print(f"  {GREEN}[2]{RESET} Best-Case  — Semua biaya > W (pruning langsung)")
    print(f"  {RED}[3]{RESET} Worst-Case — Total biaya <= W (eksplorasi penuh O(2^n))")
    while True:
        c = input("Pilihan (1/2/3) [default 1]: ").strip() or "1"
        if c in ("1", "2", "3"):
            return {"1": "balanced", "2": "best_case", "3": "worst_case"}[c]
        print(f"{RED}Pilih 1, 2, atau 3.{RESET}")


def _print_selected_actions(res: dict[str, Any]) -> None:
    actions = res["actions"]
    costs = res["costs"]
    values = res["values"]
    cap = res["capacity"]

    ref = res["friday"] if res["friday"] is not None else res["strange"]
    if ref is None:
        return

    print(f"\n{BOLD}--- Detail Item Terpilih ---{RESET}")
    print(f"Kapasitas (W)    : {cap}")
    print(f"Total Biaya      : {ref['total_cost']} / {cap}")
    print(f"Nilai Maksimal   : {ref['best_val']}")
    if not ref["indices"]:
        print(f"{DIM}(Tidak ada item yang muat dalam kapasitas W){RESET}")
    else:
        for idx in ref["indices"]:
            print(f"  • [{idx + 1}] {actions[idx]} (Biaya: {costs[idx]}, Nilai: {values[idx]})")


def menu_uji_tunggal() -> None:
    print(f"\n{BOLD}=== MENU 1: UJI INPUT TUNGGAL ==={RESET}")
    algo_mode = _ask_algo_mode()
    scenario_mode = _ask_scenario_mode()
    n = _ask_int("Masukkan ukuran input n (contoh 10 atau 20): ", min_val=0)

    if algo_mode in ("rekursif", "keduanya") and scenario_mode != "best_case" and n > 26:
        confirm = input(
            f"{YELLOW}Peringatan: n={n} pada mode Rekursif berpotensi sangat lama! Lanjut? (y/n): {RESET}"
        ).strip().lower()
        if confirm != "y":
            return

    cap_raw = input(f"Masukkan kapasitas W [Enter = otomatis {10 * n}]: ").strip()
    capacity = int(cap_raw) if cap_raw.isdigit() else None

    res = run_single(
        n=n,
        capacity=capacity,
        algo_mode=algo_mode,
        scenario_mode=scenario_mode,
    )

    print(f"\n{BOLD}Hasil Eksekusi (n={res['n']}, W={res['capacity']}, Mode={res['scenario_mode']}):{RESET}")
    if res["strange"] is not None:
        s = res["strange"]
        print(
            f"  {GREEN}[Rekursif - DFS]{RESET} "
            f"Nilai={s['best_val']} | T(n)={s['time_ms']:.4f} ms ({s['time_us']:.2f} µs) | "
            f"C(n)={s['ops']:,} simpul"
        )
    if res["friday"] is not None:
        f = res["friday"]
        print(
            f"  {YELLOW}[Iteratif - DP]{RESET}  "
            f"Nilai={f['best_val']} | T(n)={f['time_ms']:.4f} ms ({f['time_us']:.2f} µs) | "
            f"C(n)={f['ops']:,} iterasi"
        )

    if res["is_match"] is not None:
        status = f"{GREEN}IDENTIK{RESET}" if res["is_match"] else f"{RED}BERBEDA{RESET}"
        speed = f"{res['speedup']:.2f}x" if res["speedup"] != float("inf") else "∞"
        print(f"  {CYAN}[Validasi]{RESET} Hasil Kedua Algoritma: {status} | Speedup Iteratif: {speed}")

    _print_selected_actions(res)


def menu_benchmark_suite(state: dict[str, Any]) -> None:
    print(f"\n{BOLD}=== MENU 2: BENCHMARK SUITE & TABEL PERBANDINGAN ==={RESET}")
    scenario_mode = _ask_scenario_mode()
    default_str = ", ".join(str(x) for x in DEFAULT_BENCHMARK_SIZES)
    raw_sizes = input(f"Daftar ukuran n (pisahkan koma) [Enter = {default_str}]: ").strip()

    if raw_sizes:
        try:
            sizes = [int(tok.strip()) for tok in raw_sizes.split(",") if tok.strip()]
            if any(x < 0 for x in sizes):
                raise ValueError
        except ValueError:
            print(f"{RED}Format daftar n tidak valid!{RESET}")
            return
    else:
        sizes = list(DEFAULT_BENCHMARK_SIZES)

    if scenario_mode != "best_case" and any(x > 26 for x in sizes):
        max_n = max(sizes)
        print(
            f"{YELLOW}Peringatan: n={max_n} pada mode {scenario_mode} akan menjalankan "
            f"Rekursif DFS dengan kompleksitas O(2^n) (~2^{max_n} operasi) sehingga sangat lama/hang.{RESET}"
        )
        print(f"{DIM}Gunakan Menu [4] (Stress Test Iteratif DP) untuk menguji n besar seperti 50..1000.{RESET}")
        confirm = input("Tetap lanjutkan? (y/n) [default n]: ").strip().lower()
        if confirm != "y":
            return

    print(f"\n{CYAN}Menjalankan benchmark ({scenario_mode})...{RESET}")
    rows = run_benchmark_suite(sizes=sizes, scenario_mode=scenario_mode)

    state["last_benchmark"] = rows
    print("\n" + format_benchmark_table(rows))
    print(f"{GREEN}✔ Data tersimpan ke output/benchmark_results.csv{RESET}")

    buka = input("Buka visualisasi grafik HTML sekarang? (y/n) [default y]: ").strip().lower() or "y"
    if buka == "y":
        out = generate_dashboard(rows, open_browser=True, stress_rows=state["last_stress"])
        print(f"{GREEN}✔ Dashboard dibuka: {out.resolve()}{RESET}")


def menu_visualisasi(state: dict[str, Any]) -> None:
    print(f"\n{BOLD}=== MENU 3: VISUALISASI DASHBOARD HTML (T(n) & C(n)) ==={RESET}")
    rows = state["last_benchmark"]
    if not rows:
        print(f"{YELLOW}Belum ada data benchmark. Menjalankan benchmark default...{RESET}")
        rows = run_benchmark_suite(sizes=DEFAULT_BENCHMARK_SIZES, scenario_mode="balanced")
        state["last_benchmark"] = rows

    out = generate_dashboard(rows, open_browser=True, stress_rows=state["last_stress"])
    print(f"{GREEN}✔ Dashboard HTML dibuat & dibuka di browser: {out.resolve()}{RESET}")


def menu_stress_test(state: dict[str, Any]) -> None:
    print(f"\n{BOLD}=== MENU 4: STRESS TEST ITERATIF DP (n=50..1000) ==={RESET}")
    default_str = ", ".join(str(x) for x in DEFAULT_STRESS_SIZES)
    raw = input(f"Daftar ukuran n [Enter = {default_str}]: ").strip()
    if raw:
        try:
            sizes = [int(tok.strip()) for tok in raw.split(",") if tok.strip()]
        except ValueError:
            print(f"{RED}Format daftar n tidak valid!{RESET}")
            return
    else:
        sizes = list(DEFAULT_STRESS_SIZES)

    print(f"\n{YELLOW}Menjalankan stress test Iterative DP...{RESET}")
    rows = run_iterative_stress_test(sizes=sizes)

    state["last_stress"] = rows
    print("\n" + format_stress_table(rows))
    print(f"{GREEN}✔ Data stress test tersimpan ke output/stress_test_iterative.csv{RESET}")


def menu_custom_skenario() -> None:
    print(f"\n{BOLD}=== MENU 5: INPUT CUSTOM SKENARIO ==={RESET}")
    n = _ask_int("Jumlah item (1 s.d. 20): ", min_val=1)
    capacity = _ask_int("Batas Kapasitas (W): ", min_val=1)

    actions: list[str] = []
    costs: list[int] = []
    values: list[int] = []

    for i in range(n):
        print(f"\n-- Item ke-{i + 1} --")
        name = input(f"  Nama Item [Enter = Item-{i + 1}]: ").strip() or f"Item-{i + 1}"
        cost = _ask_int("  Biaya (cost): ", min_val=0)
        val = _ask_int("  Nilai (value): ", min_val=0)
        actions.append(name)
        costs.append(cost)
        values.append(val)

    algo_mode = _ask_algo_mode()
    res = run_single(
        n=n,
        capacity=capacity,
        algo_mode=algo_mode,
        scenario_mode="custom",
        custom_data=(actions, costs, values, capacity),
    )

    if res["strange"] is not None:
        s = res["strange"]
        print(
            f"\n  {GREEN}[Rekursif DFS]{RESET} Nilai={s['best_val']} | "
            f"T={s['time_ms']:.4f} ms | C={s['ops']:,} simpul"
        )
    if res["friday"] is not None:
        f = res["friday"]
        print(
            f"  {YELLOW}[Iteratif DP]{RESET}  Nilai={f['best_val']} | "
            f"T={f['time_ms']:.4f} ms | C={f['ops']:,} iterasi"
        )
    _print_selected_actions(res)


def menu_tree_preview() -> None:
    print(f"\n{BOLD}=== MENU 6: PREVIEW POHON KEPUTUSAN (n <= 4) ==={RESET}")
    n = _ask_int("Masukkan ukuran n (1 s.d. 4) [default 3]: ", min_val=1, default=3)
    if n > 4:
        print(f"{YELLOW}Dibatasi ke n=4 agar mudah dibaca di terminal.{RESET}")
        n = 4
    scenario_mode = _ask_scenario_mode()
    actions, costs, values, capacity = generate_scenario(n=n, mode=scenario_mode)
    print()
    print(trace_decision_tree(actions, capacity, costs, values))


def main() -> None:
    state: dict[str, Any] = {
        "last_benchmark": [],
        "last_stress": [],
    }

    while True:
        _print_banner()
        print("Menu Utama:")
        print(f"  {CYAN}[1]{RESET} Uji Input Tunggal (Rekursif / Iteratif / Keduanya)")
        print(f"  {CYAN}[2]{RESET} Benchmark Suite & Tabel Perbandingan (Best/Balanced/Worst)")
        print(f"  {CYAN}[3]{RESET} Buka Visualisasi Dashboard HTML (Grafik T(n), C(n) & PNG)")
        print(f"  {CYAN}[4]{RESET} Stress Test Iteratif DP (hingga n=1000)")
        print(f"  {CYAN}[5]{RESET} Input Custom Skenario")
        print(f"  {CYAN}[6]{RESET} Preview Pohon Keputusan (n <= 4)")
        print(f"  {RED}[0]{RESET} Keluar\n")

        choice = input("Pilih menu [0-6]: ").strip()
        if choice == "1":
            menu_uji_tunggal()
        elif choice == "2":
            menu_benchmark_suite(state)
        elif choice == "3":
            menu_visualisasi(state)
        elif choice == "4":
            menu_stress_test(state)
        elif choice == "5":
            menu_custom_skenario()
        elif choice == "6":
            menu_tree_preview()
        elif choice == "0":
            print(f"\n{CYAN}Selesai.{RESET}")
            sys.exit(0)
        else:
            print(f"{RED}Pilihan tidak dikenali, masukkan angka 0-6.{RESET}")

        input(f"\n{DIM}Tekan [Enter] untuk kembali ke menu utama...{RESET}")


if __name__ == "__main__":
    main()
