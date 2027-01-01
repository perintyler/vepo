import unittest
from held_Q import complete_ledger,load_rows
import queue_report,bench_guard
class Matrix(unittest.TestCase):
    def test_judge_to_report(self):
        for load,ok in (([1],True),([8],False),(None,False),([float('nan')],False)):
            noisy=bool(bench_guard.judge({'loadavg':load},{'loadavg':[1]},4,1,.5))
            if ok:self.assertIn('3 rounds',queue_report.render(*load_rows(complete_ledger(),noisy)))
            else:
                with self.assertRaises(ValueError):load_rows(complete_ledger(),noisy)
