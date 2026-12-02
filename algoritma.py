"""
algoritma.py — Implementasi 0/1 Knapsack:
1. Rekursif: DFS Backtracking dengan Pruning
2. Iteratif: Dynamic Programming (Bottom-Up Tabulation)
"""

from __future__ import annotations
import random


def generate_scenario(
    n: int,
    mode: str = "balanced",
    capacity: int | None = None,
    seed: int = 42,
) -> tuple[list[str], list[int], list[int], int]:
    """Membuat dataset uji (items, costs, values, max_capacity) untuk kedua algoritma."""
    if n < 0:
        raise ValueError("Nilai n tidak boleh negatif.")

    rng = random.Random(seed + n)
    max_capacity = (10 * n) if capacity is None else capacity

    actions: list[str] = []
    costs: list[int] = []
    values: list[int] = []

    for i in range(n):
        actions.append(f"Item {i + 1}")

        if mode == "best_case":
            cost = max_capacity + rng.randint(5, 30)
            value = rng.randint(20, 90)
        elif mode == "worst_case":
            safe_upper = max(1, max_capacity // max(1, n) // 2) if n > 0 else 1
            cost = rng.randint(1, min(5, safe_upper))
            value = rng.randint(10, 80)
        elif mode == "balanced":
            cost = rng.randint(4, 24)
            value = rng.randint(10, 95)
        else:
            raise ValueError(f"Mode skenario tidak dikenal: {mode}")

        costs.append(cost)
        values.append(value)

    return actions, costs, values, max_capacity


def strange_dfs_backtracking(
    n: int,
    capacity: int,
    costs: list[int],
    values: list[int],
) -> tuple[int, int, list[int]]:
    """Rekursif DFS Backtracking dengan pruning (O(2^n) worst-case, Omega(n) best-case)."""
    best_val = 0
    best_indices: list[int] = []
    ops_count = 0
    chosen: list[int] = []

    def dfs(idx: int, current_cost: int, current_val: int) -> None:
        nonlocal best_val, best_indices, ops_count
        ops_count += 1

        if current_cost > capacity:
            return

        if idx == n:
            if current_val > best_val:
                best_val = current_val
                best_indices = chosen.copy()
            return

        chosen.append(idx)
        dfs(idx + 1, current_cost + costs[idx], current_val + values[idx])
        chosen.pop()

        dfs(idx + 1, current_cost, current_val)

    dfs(0, 0, 0)
    return best_val, ops_count, best_indices


def friday_iterative_dp(
    n: int,
    capacity: int,
    costs: list[int],
    values: list[int],
) -> tuple[int, int, list[int]]:
    """Iteratif Dynamic Programming Bottom-Up Tabulation (Theta(n * W))."""
    if n == 0 or capacity <= 0:
        return 0, 0, []

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    ops_count = 0

    for i in range(1, n + 1):
        cost_i = costs[i - 1]
        val_i = values[i - 1]
        for w in range(1, capacity + 1):
            ops_count += 1
            if cost_i <= w:
                ambil = val_i + dp[i - 1][w - cost_i]
                lewati = dp[i - 1][w]
                dp[i][w] = ambil if ambil > lewati else lewati
            else:
                dp[i][w] = dp[i - 1][w]

    best_indices: list[int] = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            best_indices.append(i - 1)
            w -= costs[i - 1]
    best_indices.reverse()

    return dp[n][capacity], ops_count, best_indices


def trace_decision_tree(
    actions: list[str],
    capacity: int,
    costs: list[int],
    values: list[int],
) -> str:
    """Visualisasi teks pohon keputusan untuk input kecil (n <= 4)."""
    n = len(actions)
    if n > 4:
        return "Preview pohon keputusan hanya tersedia untuk n <= 4."

    lines: list[str] = [f"ROOT (W = {capacity})"]

    def _walk(
        idx: int,
        cur_cost: int,
        cur_val: int,
        prefix: str,
        is_last: bool,
        decision_label: str,
    ) -> None:
        connector = "└── " if is_last else "├── "
        if cur_cost > capacity:
            lines.append(
                f"{prefix}{connector}{decision_label} "
                f"[Biaya={cur_cost} > {capacity} -> PRUNED]"
            )
            return

        if idx == n:
            lines.append(
                f"{prefix}{connector}{decision_label} "
                f"[LEAF | Biaya={cur_cost}/{capacity}, Nilai={cur_val}]"
            )
            return

        lines.append(
            f"{prefix}{connector}{decision_label} "
            f"(Biaya={cur_cost}, Nilai={cur_val})"
        )
        child_prefix = prefix + ("    " if is_last else "│   ")
        item = actions[idx]

        _walk(
            idx + 1,
            cur_cost + costs[idx],
            cur_val + values[idx],
            child_prefix,
            False,
            f"[AMBIL] {item} (+{costs[idx]}W, +{values[idx]}V)",
        )
        _walk(
            idx + 1,
            cur_cost,
            cur_val,
            child_prefix,
            True,
            f"[LEWATI] {item}",
        )

    if n == 0:
        lines.append("└── (Kosong)")
    else:
        _walk(
            1,
            costs[0],
            values[0],
            "",
            False,
            f"[AMBIL] {actions[0]} (+{costs[0]}W, +{values[0]}V)",
        )
        _walk(
            1,
            0,
            0,
            "",
            True,
            f"[LEWATI] {actions[0]}",
        )

    return "\n".join(lines)
