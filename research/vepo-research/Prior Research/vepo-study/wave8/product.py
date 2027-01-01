from pin import *
extra={
'P':'''    def test_previous_child_becomes_an_ancestor(self):
        tracker = ps.TreeTracker(1)
        tracker.observe({1: proc(0), 2: proc(1, 1)}, 0)
        tracker.observe({1: proc(2), 2: proc(0, 7, 80), 3: proc(1, 2, 20)}, 1)
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_daemon_returns_to_tree_after_unchanged_first_sample(self):
        daemon = proc(0, 8)
        tracker = ps.TreeTracker(1, match=lambda pid, p: pid == 2, baseline={2: daemon})
        tracker.observe({1: proc(0), 2: daemon}, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        tracker.observe({1: proc(0), 2: proc(0, 10)}, 1)
        tracker.observe({1: proc(0), 2: proc(1, 14)}, 2)
        self.assertEqual(tracker.detached_cpu_s(), 2)
        self.assertEqual(tracker.quiet_at(2), 2)

    def test_exact_cpu_limit_is_quiet(self):
        tracker = ps.TreeTracker(1, match=lambda pid, p: pid == 2)
        tracker.observe({2: proc(0, 0)}, 0)
        tracker.observe({2: proc(0, 0.125)}, 0.5)
        self.assertEqual(tracker.quiet_at(0, window=0.5, fraction=0.25), 0)
''',
'Q':'''    def test_wall_time_must_exceed_selection_time(self):
        row = clean_row()
        row["wall_s"] = row["select_s"]
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_audit_cannot_supply_the_only_success(self):
        row = clean_row()
        row["runs"][0]["pass"] = False
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_flake_schedule_shifts_with_trial_and_requires_complete_batches(self):
        labels = report.CASES["flake4"]
        row = dict(clean_row(), case="flake4", selected=labels, labels=labels,
                   accepted=labels, trial=1, checks=3, total=6)
        row["runs"] = [
            {"set": labels, "pass": i != 4, "injected": i == 4, "seconds": 1}
            for i in range(6)
        ]
        report.validate(row)
        # The next observation is on schedule but cannot complete a batch of three.
        row["runs"].append(dict(row["runs"][-1]))
        row.update(checks=4, total=7)
        with self.assertRaises(ValueError):
            report.validate(row)
''',
'B':'''    def test_bad_harness_load_does_not_hide_busy_start(self):
        reasons = bench_guard.judge({"loadavg": [2.25]}, {"loadavg": [0]}, 4, -1, 0.5)
        self.assertEqual(len(reasons), 2)
        self.assertIn("load 2.25 at start is above 2.0 (0.5 x 4 cores)", reasons)

    def test_end_limit_arithmetic_error_is_reported(self):
        low = {"loadavg": [0]}
        # Mixing a float and an integer too large to convert raises OverflowError.
        self.assertEqual(bench_guard.judge(low, None, 1, 10**400, 0.5), [])
        reasons = bench_guard.judge(low, low, 1, 10**400, 0.5)
        self.assertEqual(len(reasons), 1)
        self.assertIn("end", reasons[0])

    def test_overflow_and_missing_load_are_both_reported(self):
        self.assertEqual(len(bench_guard.judge({}, None, 4, 0, 1e308)), 2)
''',
'R':'''    def test_legacy_conversion_boundaries(self):
        values = [-0.0005, 0.00099, 10**16, {"value": 1}, " NaN ", True]
        rows = [json.dumps({"mode": "native", "args": [], "ms": ms}) for ms in values]
        records, malformed = self.parse(rows)
        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(r["_line"], r["duration_us"]) for r in records],
            [(2, 0), (3, 10**19), (4, 0), (6, 1000)],
        )
'''}
def apply():
    targets={}
    requests=[]
    for c,s in extra.items():
        p='scripts/'+tests[c]+'.py'
        label=classes[c][0]if c!='B'else 'BenchGuardTests'
        anchor='class '+label+'(unittest.TestCase):\n'
        targets[p]=[label]
        requests.append([p,anchor,anchor+s+'\n'])
    packet=editor.packet(seed,targets)
    changes=editor.prepare(packet,requests)
    tag=prefix+'product'
    if head(tag)is None:cli('fork',seed,tag)
    if head(tag)==seed:print(editor.apply(tag,packet,requests))
    pin=head(tag)
    files={p['path']:p['content'].encode()for p in changes}
    record=inspect(pin,files)
    for p,b in files.items():(base/'final'/Path(p).name).write_bytes(b)
    save(base/'product.json',dict(packet=packet,requests=requests,**record))
    (root/'boundaries.id').write_text(pin+'\n')
if __name__=='__main__':apply()
