"""
benchmark.py — Mesin Pengukur Performa & Ekspor Data Tugas Besar AKA

Mengukur:
1. T(n) : Running time empiris (nanodetik -> mikrodetik & milidetik) via time.perf_counter_ns()
2. C(n) : Jumlah operasi dasar yang dievaluasi masing-masing algoritma
3. Validasi kesamaan hasil optimal antara Doctor Strange (Rekursif) dan F.R.I.D.A.Y. (Iteratif)
4. Ekspor hasil tabel ke CSV agar mudah diolah oleh tim laporan/presentasi.
"""

from __future__ import annotations
import csv
import time
from pathlib import Path
from typing import Any

from algoritma import (
    friday_iterative_dp,
    generate_scenario,
    strange_dfs_backtracking,
)


DEFAULT_BENCHMARK_SIZES = [5, 10, 15, 18, 20, 22, 24]
DEFAULT_STRESS_SIZES = [50, 100, 250, 500, 1000]


def _measure_call(func, *args) -> tuple[Any, float, float]:
    """Menjalankan fungsi target sambil mengukur waktu eksekusi presisi tinggi.

    Returns
    -------
    tuple[Any, float, float]
        (hasil_fungsi, durasi_ms, durasi_us)
    """
    start_ns = time.perf_counter_ns()
    result = func(*args)
    elapsed_ns = time.perf_counter_ns() - start_ns
    return result, elapsed_ns / 1_000_000.0, elapsed_ns / 1_000.0


def run_single(
    n: int,
    capacity: int | None = None,
    algo_mode: str = "keduanya",
    scenario_mode: str = "balanced",
    custom_data: tuple[list[str], list[int], list[int], int] | None = None,
) -> dict[str, Any]:
    """Menjalankan uji tunggal untuk 1 ukuran input n dan mode algoritma pilihan user.

    Parameters
    ----------
    n : int
        Jumlah opsi keputusan.
    capacity : int | None
        Kapasitas W (None = otomatis 10 * n).
    algo_mode : str
        "rekursif", "iteratif", atau "keduanya".
    scenario_mode : str
        "balanced", "best_case", atau "worst_case".
    custom_data : tuple | None
        Jika disediakan, memakai (actions, costs, values, max_capacity) dari input manual.
    """
    if custom_data is not None:
        actions, costs, values, max_capacity = custom_data
        n = len(actions)
    else:
        actions, costs, values, max_capacity = generate_scenario(
            n=n, mode=scenario_mode, capacity=capacity
        )

    output: dict[str, Any] = {
        "n": n,
        "capacity": max_capacity,
        "scenario_mode": "custom" if custom_data is not None else scenario_mode,
        "algo_mode": algo_mode,
        "actions": actions,
        "costs": costs,
        "values": values,
        "strange": None,
        "friday": None,
        "is_match": None,
        "speedup": None,
    }

    if algo_mode in ("rekursif", "keduanya"):
        (val_s, ops_s, idx_s), ms_s, us_s = _measure_call(
            strange_dfs_backtracking, n, max_capacity, costs, values
        )
        output["strange"] = {
            "best_val": val_s,
            "ops": ops_s,
            "indices": idx_s,
            "time_ms": ms_s,
            "time_us": us_s,
            "total_cost": sum(costs[i] for i in idx_s),
        }

    if algo_mode in ("iteratif", "keduanya"):
        (val_f, ops_f, idx_f), ms_f, us_f = _measure_call(
            friday_iterative_dp, n, max_capacity, costs, values
        )
        output["friday"] = {
            "best_val": val_f,
            "ops": ops_f,
            "indices": idx_f,
            "time_ms": ms_f,
            "time_us": us_f,
            "total_cost": sum(costs[i] for i in idx_f),
        }

    if output["strange"] is not None and output["friday"] is not None:
        output["is_match"] = (
            output["strange"]["best_val"] == output["friday"]["best_val"]
        )
        t_s = output["strange"]["time_ms"]
        t_f = output["friday"]["time_ms"]
        output["speedup"] = (t_s / t_f) if t_f > 0 else float("inf")

    return output


def run_benchmark_suite(
    sizes: list[int] | None = None,
    scenario_mode: str = "balanced",
    capacity_override: int | None = None,
    csv_path: str | Path = "output/benchmark_results.csv",
) -> list[dict[str, Any]]:
    """Menjalankan pengujian beruntun pada berbagai ukuran n (Strange vs F.R.I.D.A.Y.).

    Secara default menguji n = [5, 10, 15, 18, 20, 22, 24] dengan W = 10 * n.
    Hasil otomatis diekspor ke file CSV.
    """
    test_sizes = DEFAULT_BENCHMARK_SIZES if sizes is None else sorted(set(sizes))
    rows: list[dict[str, Any]] = []

    for n in test_sizes:
        res = run_single(
            n=n,
            capacity=capacity_override,
            algo_mode="keduanya",
            scenario_mode=scenario_mode,
        )
        s = res["strange"]
        f = res["friday"]

        row = {
            "n": n,
            "W": res["capacity"],
            "scenario_mode": scenario_mode,
            "strange_val": s["best_val"],
            "friday_val": f["best_val"],
            "match": res["is_match"],
            "strange_time_ms": round(s["time_ms"], 4),
            "strange_time_us": round(s["time_us"], 2),
            "friday_time_ms": round(f["time_ms"], 4),
            "friday_time_us": round(f["time_us"], 2),
            "strange_ops": s["ops"],
            "friday_ops": f["ops"],
            "speedup": round(res["speedup"], 2) if res["speedup"] != float("inf") else 0.0,
        }
        rows.append(row)

    _export_csv(rows, Path(csv_path))
    return rows


def run_iterative_stress_test(
    sizes: list[int] | None = None,
    scenario_mode: str = "balanced",
    capacity_override: int | None = None,
    csv_path: str | Path = "output/stress_test_iterative.csv",
) -> list[dict[str, Any]]:
    """Pengujian skala besar khusus F.R.I.D.A.Y. (Iteratif) hingga n = 1000."""
    test_sizes = DEFAULT_STRESS_SIZES if sizes is None else sorted(set(sizes))
    rows: list[dict[str, Any]] = []

    for n in test_sizes:
        res = run_single(
            n=n,
            capacity=capacity_override,
            algo_mode="iteratif",
            scenario_mode=scenario_mode,
        )
        f = res["friday"]
        rows.append(
            {
                "n": n,
                "W": res["capacity"],
                "scenario_mode": scenario_mode,
                "friday_val": f["best_val"],
                "friday_time_ms": round(f["time_ms"], 4),
                "friday_time_us": round(f["time_us"], 2),
                "friday_ops": f["ops"],
            }
        )

    _export_csv(rows, Path(csv_path))
    return rows


def _export_csv(rows: list[dict[str, Any]], path: Path) -> None:
    """Menyimpan daftar hasil benchmark ke file CSV."""
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def format_benchmark_table(rows: list[dict[str, Any]]) -> str:
    """Membentuk tabel ASCII rapi untuk perbandingan running time di terminal."""
    if not rows:
        return "(Belum ada data benchmark)"

    headers = [
        "n",
        "W",
        "Rekursif T(n) ms",
        "Iteratif T(n) ms",
        "Rekursif C(n) ops",
        "Iteratif C(n) ops",
        "Nilai",
        "Speedup",
    ]
    body: list[list[str]] = []
    for r in rows:
        match_mark = "OK" if r["match"] else "MISMATCH!"
        speed_txt = f"{r['speedup']:.2f}x" if r["speedup"] > 0 else "-"
        body.append(
            [
                str(r["n"]),
                str(r["W"]),
                f"{r['strange_time_ms']:.4f}",
                f"{r['friday_time_ms']:.4f}",
                f"{r['strange_ops']:,}",
                f"{r['friday_ops']:,}",
                f"{r['strange_val']} ({match_mark})",
                speed_txt,
            ]
        )

    return _render_ascii_table(headers, body)


def format_stress_table(rows: list[dict[str, Any]]) -> str:
    """Membentuk tabel ASCII rapi untuk Stress Test Iteratif hingga n=1000."""
    if not rows:
        return "(Belum ada data stress test)"

    headers = ["n", "W", "Iteratif T(n) ms", "Iteratif C(n) ops", "Nilai Optimal"]
    body = [
        [
            str(r["n"]),
            str(r["W"]),
            f"{r['friday_time_ms']:.4f}",
            f"{r['friday_ops']:,}",
            str(r["friday_val"]),
        ]
        for r in rows
    ]
    return _render_ascii_table(headers, body)


def _render_ascii_table(headers: list[str], rows: list[list[str]]) -> str:
    """Helper umum untuk merender tabel ASCII dengan lebar kolom otomatis."""
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_line = "| " + " | ".join(h.center(widths[i]) for i, h in enumerate(headers)) + " |"

    lines = [sep, header_line, sep]
    for row in rows:
        formatted = []
        for i, cell in enumerate(row):
            # Angka rata kanan, teks biasa rata kiri
            if i < len(row) - 2 or i in (0, 1):
                formatted.append(cell.rjust(widths[i]))
            else:
                formatted.append(cell.ljust(widths[i]))
        lines.append("| " + " | ".join(formatted) + " |")
    lines.append(sep)
    return "\n".join(lines)
