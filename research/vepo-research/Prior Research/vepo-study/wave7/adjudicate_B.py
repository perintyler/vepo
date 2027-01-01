import unittest

from bench_guard import judge


class BenchAdjudication(unittest.TestCase):
    def test_omitted_end_does_not_require_an_end_limit(self):
        self.assertEqual(judge({"loadavg": [0]}, None, 1, 1e308, 1e308), [])

    def test_end_overflow_preserves_a_valid_start_reason(self):
        reasons = judge({"loadavg": [1.1e308]}, {"loadavg": [0]}, 1, 1e308, 1e308)
        expected = (
            f"load {1.1e308:.2f} at start is above {1e308:.1f} "
            f"({1e308:g} x 1 cores)"
        )
        self.assertIn(expected, reasons)
        self.assertEqual(len(reasons), 2)

    def test_large_integer_limit_stays_finite(self):
        self.assertEqual(judge({"loadavg": [0]}, None, 1, 0, 10**400), [])


if __name__ == "__main__":
    unittest.main()
