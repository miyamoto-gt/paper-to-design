"""design.md「予想の判定」→「正しければどうなるはずか」のテスト。

実行：python -m unittest test_prediction_check.py（code/ で）
"""

import unittest

from prediction_check import HIGH, POLICY, RANDOM, beats, far, judge


def occurred(result, text):
    return next(o for t, o, _ in result["conditions"] if t.startswith(text))


def holds(result, text):
    return next(h for t, h in result["claims"] if t.startswith(text))


class TestPredictionCheck(unittest.TestCase):
    def test_clear_order(self):
        """3回とも同じ値で Policy 95、High conf. 80、Random 20。"""
        res = judge({POLICY: [95] * 3, HIGH: [80] * 3, RANDOM: [20] * 3})
        self.assertTrue(holds(res, "順位"))
        self.assertTrue(far([95] * 3, [80] * 3))
        self.assertFalse(occurred(res, "High conf. が Policy"))
        self.assertFalse(occurred(res, "3つの差"))
        self.assertTrue(occurred(res, "High conf. が Random に大きく"))  # 80 対 20
        self.assertFalse(res["missed"])

    def test_example_from_notes(self):
        """本文の例：平均の差 1 は標準偏差より小さいので差なし。"""
        h, p = [88, 92, 90], [85, 96, 92]
        self.assertFalse(beats(p, h))
        self.assertFalse(beats(h, p))

    def test_high_beats_policy_is_miss(self):
        res = judge({POLICY: [60, 62, 61], HIGH: [80, 81, 79], RANDOM: [20, 22, 21]})
        self.assertTrue(occurred(res, "High conf. が Policy"))
        self.assertTrue(res["missed"])

    def test_all_within_noise(self):
        res = judge({POLICY: [40, 60, 50], HIGH: [45, 55, 52], RANDOM: [38, 62, 49]})
        self.assertTrue(occurred(res, "3つの差"))
        self.assertFalse(res["missed"])
        self.assertTrue(holds(res, "High conf. と Random が近い"))

    def test_difference_equal_to_sd_is_no_win(self):
        """差がちょうど標準偏差と等しい → 差なし。"""
        a, b = [11, 12, 13], [10, 10, 10]  # 平均の差 2、標準偏差 1 と 0 → 勝ち
        self.assertTrue(beats(a, b))
        a, b = [9, 11, 13], [9, 9, 9]      # 平均の差 2、標準偏差 2 → 差なし
        self.assertFalse(beats(a, b))

    def test_wrong_number_of_runs(self):
        with self.assertRaises(ValueError):
            judge({POLICY: [1, 2], HIGH: [1, 2, 3], RANDOM: [1, 2, 3]})


if __name__ == "__main__":
    unittest.main()
