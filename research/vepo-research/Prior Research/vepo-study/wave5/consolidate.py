from pathlib import Path
r=Path(__file__).resolve().parent
src=r/'code/v5a9'
dest=r/'final'
for p in src.glob('*.py'):
    if p.name.startswith('test'):continue
    s=p.read_text()
    if p.name=='queue_report.py':
        s=s.replace('''    ):
        raise ValueError("invalid charges or timing")
    if (
        row["labels"] != labels''','''        or row["labels"] != labels''')
    if p.name=='bench_guard.py':
        s=s.replace('from decimal import Decimal','from collections.abc import Mapping\nfrom decimal import Decimal').replace('isinstance(snapshot, dict)','isinstance(snapshot, Mapping)')
    if p.name=='proc_sampler.py':
        s=s.replace('self.prior_cpu','self._prior_cpu').replace('A counter reset starts a new charge without discarding earlier CPU.', 'A lower counter reveals a reset. Reuse with a higher counter\n                # cannot be distinguished from continued work on this snapshot.')
    (dest/p.name).write_text(s)
for letter,suffix,start in [('B','bench_guard','class BenchGuardTests'),('P','proc_sampler','def proc('),('Q','queue_bench','def clean_row('),('R','replay_trace','class ReplayTraceTests')]:
    file='test_'+suffix+'.py'
    s=(r/'base'/file).read_text()
    t=(src/('test_evidence_'+letter+'.py')).read_text()
    t=t[t.index(start):]
    if letter=='B':
        t=t.replace('judge(', 'bench_guard.judge(')
        t+='''
    def test_only_compute_requested_limits(self):
        quiet = {"loadavg": [0]}
        self.assertEqual(bench_guard.judge(quiet, None, 1, 1e308, 1e308), [])
        self.assertTrue(bench_guard.judge({"loadavg": [10**401]}, None, 1, 0, 10**400))
'''
    elif letter=='P':t=t.replace('TreeTracker(', 'ps.TreeTracker(')
    elif letter=='Q':
        t=t.replace('validate(', 'report.validate(').replace('CASES[','report.CASES[').replace('load(path)','report.load(path)')
        s=s.replace('import json','import copy\nimport json')
    else:
        t=t.replace('ReplayTraceTests','TraceTimingTests').replace('parse_trace_file_with_stats(', 'replay_trace.parse_trace_file_with_stats(')
        s=s.replace('from pathlib import Path','from pathlib import Path\nfrom unittest.mock import patch')
        t=t[:t.index('    def test_json_limits')]+'''    def test_json_decoder_limits_count_as_malformed(self):
        # The decoder's actual nesting and digit limits vary by interpreter.
        decode = json.loads

        def limited_decode(line):
            if line == "deep":
                raise RecursionError("nesting limit")
            if line == "long":
                raise ValueError("digit limit")
            return decode(line)

        with patch.object(json, "loads", side_effect=limited_decode):
            records, malformed = self.parse(["long", "deep", '{"surface":"modern"}'])
        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "modern", "_line": 3}])

'''+t[t.index('    def parse(self, rows):'):]
    s=s.replace('if __name__ == "__main__":',t.rstrip()+'\n\n\nif __name__ == "__main__":')
    (dest/file).write_text(s)
p=dest/'bench_guard.py'
s=p.read_text().replace('from decimal import Decimal','from decimal import Decimal\nfrom numbers import Rational, Real')
a=s.index('def _valid_load(');b=s.index('def judge(',a)
s=s[:a]+'''def _valid_load(value) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, Decimal):
        return value.is_finite() and value >= 0
    if isinstance(value, Rational):
        return value >= 0
    return isinstance(value, Real) and math.isfinite(value) and value >= 0


def _format_load(value, spec: str) -> str:
    try:
        return format(value, spec)
    except (ArithmeticError, TypeError, ValueError):
        # Python can reject float formatting for large integers and fractions.
        if isinstance(value, int):
            return format(Decimal(value), spec)
        return str(value)


'''+s[b:]
s=s.replace('except OverflowError:\n            limits','except (ArithmeticError, TypeError):\n            limits').replace('except OverflowError:\n                limits','except (ArithmeticError, TypeError):\n                limits')
p.write_text(s)
p=dest/'test_bench_guard.py'
s=p.read_text().replace('from pathlib import Path\n\nHERE','from decimal import Decimal\nfrom pathlib import Path\n\nHERE')
s=s.replace('    def test_only_compute_requested_limits', '''    def test_decimal_load_and_limit(self):
        above = {"loadavg": [Decimal("3")]}
        self.assertEqual(bench_guard.judge(above, None, 4, 1, Decimal("0.5")),
                         ["load 3.00 at start is above 2.0 (0.5 x 4 cores)"])
        self.assertTrue(bench_guard.judge({"loadavg": [Decimal("NaN")]}, None, 4, 1, 0.5))

    def test_only_compute_requested_limits''')
p.write_text(s)
p=dest/'bench_guard.py'
s=p.read_text().replace('valid_cpus = type(cpus) is int and cpus > 0','valid_cpus = isinstance(cpus, int) and not isinstance(cpus, bool) and cpus > 0').replace('load limit at {when} is not finite','cannot compute a finite load limit at {when}')
p.write_text(s)
p=dest/'test_bench_guard.py'
s=p.read_text().replace('from decimal import Decimal','from decimal import Decimal\nfrom enum import IntEnum')
s=s.replace('    def test_decimal_load_and_limit(self):','''    def test_integer_subclasses_are_valid_core_counts(self):
        class Cores(IntEnum):
            FOUR = 4

        self.assertEqual(bench_guard.judge({"loadavg": [1]}, None, Cores.FOUR, 1, 0.5), [])

    def test_decimal_load_and_limit(self):''')
p.write_text(s)
p=dest/'proc_sampler.py'
s=p.read_text().replace('def descendants(procs: dict[int, Proc], root: int) -> set[int]:','''def descendants(procs: dict[int, Proc], root: int, *, blocked: set[int] | None = None) -> set[int]:
    """Walk children without crossing excluded parents in a cyclic snapshot."""''')
s=s.replace('            if kid not in out:', '            if kid not in out and (blocked is None or kid not in blocked):')
s=s.replace('descendants(procs, self.root) - skip','descendants(procs, self.root, blocked=skip)').replace('descendants(procs, pid) - tree - skip','descendants(procs, pid, blocked=skip) - tree')
p.write_text(s)
p=dest/'test_proc_sampler.py'
s=p.read_text().replace('    def test_detached_charges_survive_counter_drops(self):','''    def test_cycle_cannot_claim_an_ancestors_other_children(self):
        tracker = ps.TreeTracker(1)
        tracker.observe({1: proc(2), 2: proc(1), 3: proc(1), 4: proc(2)}, 0)
        self.assertEqual(tracker.seen, {3})
        tracker.observe({1: proc(2), 2: proc(0), 3: proc(1), 4: proc(2, 30)}, 1)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_detached_charges_survive_counter_drops(self):''')
p.write_text(s)
