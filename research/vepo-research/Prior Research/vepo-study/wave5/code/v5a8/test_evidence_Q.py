import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import queue_report

class ValidateTypes(unittest.TestCase):
    def row(self):
        return {"case":"plain", "selected":"", "runs":[{"set":"", "pass":True, "seconds":1.0}], "labels":"", "total":1, "checks":0, "select_s":1.0, "wall_s":2.0, "trial":0, "ok":True, "method":"rescue", "accepted":"", "strict_exit":0}

    def test_rejects_bad_numbers_and_flags(self):
        cases = [("select_s", float("nan")), ("wall_s", float("inf")), ("select_s", True), ("checks", 1.0), ("total", True), ("trial", -1), ("trial", 1.0), ("ok", 1)]
        for key, value in cases:
            row = self.row(); row[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                queue_report.validate(row)
        row = self.row(); row["runs"][0]["seconds"] = float("nan")
        with self.assertRaises(ValueError): queue_report.validate(row)
        row = self.row(); row["runs"][0]["seconds"] = True
        with self.assertRaises(ValueError): queue_report.validate(row)

    def test_optional_injected_must_be_bool(self):
        row = self.row(); row["injected"] = 0
        with self.assertRaises(ValueError): queue_report.validate(row)

    def test_load_requires_trial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / "load.json").write_text('{"noisy": false}')
            (root / "runs.jsonl").write_text(json.dumps({"case":"plain","method":"rescue"}) + "\n")
            with self.assertRaises(ValueError): queue_report.load(root)

if __name__ == "__main__": unittest.main()
