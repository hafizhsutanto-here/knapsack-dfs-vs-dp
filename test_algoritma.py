"""
test_algoritma.py — Unit Test Validasi Kebenaran Algoritma Tugas Besar AKA

Jalankan perintah berikut setelah kamu selesai mengisi `algoritma.py`:
    python -m unittest test_algoritma.py -v
"""

import unittest

from algoritma import (
    friday_iterative_dp,
    generate_scenario,
    strange_dfs_backtracking,
    trace_decision_tree,
)


class TestMultiverseAlgorithms(unittest.TestCase):
    def test_generate_scenario_shapes(self):
        for mode in ("balanced", "best_case", "worst_case"):
            actions, costs, values, cap = generate_scenario(8, mode=mode)
            self.assertEqual(len(actions), 8)
            self.assertEqual(len(costs), 8)
            self.assertEqual(len(values), 8)
            self.assertEqual(cap, 80)

    def test_trace_decision_tree_small(self):
        actions, costs, values, cap = generate_scenario(3, mode="balanced")
        tree_str = trace_decision_tree(actions, cap, costs, values)
        self.assertIn("ROOT", tree_str)
        self.assertIn("[AMBIL]", tree_str)
        self.assertIn("[LEWATI]", tree_str)

    def test_edge_cases(self):
        # n = 0
        val_s, _, idx_s = strange_dfs_backtracking(0, 50, [], [])
        val_f, _, idx_f = friday_iterative_dp(0, 50, [], [])
        self.assertEqual(val_s, 0)
        self.assertEqual(val_f, 0)
        self.assertEqual(idx_s, [])
        self.assertEqual(idx_f, [])

        # capacity = 0
        val_s, _, idx_s = strange_dfs_backtracking(3, 0, [5, 10, 15], [10, 20, 30])
        val_f, _, idx_f = friday_iterative_dp(3, 0, [5, 10, 15], [10, 20, 30])
        self.assertEqual(val_s, 0)
        self.assertEqual(val_f, 0)
        self.assertEqual(idx_s, [])
        self.assertEqual(idx_f, [])

    def test_known_knapsack_case(self):
        costs = [10, 20, 30]
        values = [60, 100, 120]
        capacity = 50

        val_s, ops_s, idx_s = strange_dfs_backtracking(3, capacity, costs, values)
        val_f, ops_f, idx_f = friday_iterative_dp(3, capacity, costs, values)

        self.assertEqual(val_s, 220)
        self.assertEqual(val_f, 220)
        self.assertEqual(idx_s, [1, 2])
        self.assertEqual(idx_f, [1, 2])
        self.assertGreater(ops_s, 0)
        self.assertGreater(ops_f, 0)

    def test_equivalence_across_modes(self):
        for mode in ("balanced", "best_case", "worst_case"):
            for n in range(1, 13):
                _, costs, values, cap = generate_scenario(n, mode=mode, seed=99)
                val_s, ops_s, idx_s = strange_dfs_backtracking(n, cap, costs, values)
                val_f, ops_f, idx_f = friday_iterative_dp(n, cap, costs, values)

                self.assertEqual(
                    val_s,
                    val_f,
                    msg=f"Skor tidak sama pada n={n}, mode={mode}",
                )
                self.assertGreater(ops_s, 0)
                self.assertGreater(ops_f, 0)
                self.assertLessEqual(sum(costs[i] for i in idx_s), cap)
                self.assertLessEqual(sum(costs[i] for i in idx_f), cap)
                self.assertEqual(sum(values[i] for i in idx_s), val_s)
                self.assertEqual(sum(values[i] for i in idx_f), val_f)


if __name__ == "__main__":
    unittest.main()
