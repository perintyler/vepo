import unittest

from queue_report import CASES, validate


class QueueAdjudication(unittest.TestCase):
    def test_required_fields_must_have_a_value_of_the_required_type(self):
        labels = CASES["clean4"]
        for field in ("select_s", "wall_s", "seconds", "checks", "total", "ok"):
            with self.subTest(field=field):
                row = {
                    "case": "clean4",
                    "method": "queue",
                    "labels": labels,
                    "selected": labels,
                    "accepted": labels,
                    "checks": 1,
                    "total": 2,
                    "select_s": 1,
                    "wall_s": 2,
                    "ok": True,
                    "runs": [{"set": labels, "pass": True, "seconds": 0} for _ in range(2)],
                }
                validate(row)
                del (row["runs"][0] if field == "seconds" else row)[field]
                with self.assertRaises(ValueError):
                    validate(row)


if __name__ == "__main__":
    unittest.main()
