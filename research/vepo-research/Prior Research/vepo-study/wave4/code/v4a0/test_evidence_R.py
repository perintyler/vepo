import json, tempfile, unittest
from pathlib import Path
import replay_trace as r

class Evidence(unittest.TestCase):
    def test_bad_legacy_ms_skipped_and_line_numbers_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'trace'
            p.write_text('\n'.join([json.dumps({"mode":"x","args":[],"ms":-1}),json.dumps({"mode":"x","args":[],"ms":"Infinity"}),json.dumps({"mode":"x","args":[],"ms":None})]))
            rows,bad=r.parse_trace_file_with_stats(p)
            self.assertEqual(bad,2); self.assertEqual(rows[0]['_line'],3); self.assertEqual(rows[0]['duration_us'],0)
