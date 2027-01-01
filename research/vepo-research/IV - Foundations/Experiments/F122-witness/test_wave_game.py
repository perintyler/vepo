from dataclasses import replace
from fractions import Fraction as F
import unittest

from ancestry import Extension
from wave_game import Game, SCALE, TILTS, _wave, bound, certify, run


ROOT = "0" * 64
PANEL = ("a.py",)
GAME = Game(((), (0, 0), (0,), (0, 1)), F(2, 3), 4, 14)


def extend(parent, index):
    return Extension(index, parent, f"{index:064x}")


class WaveGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = certify(GAME)

    def test_mixed_depth_moments(self):
        # One shared stem, one short leaf and one longer leaf.
        wave = _wave((0, 1, 1, 3), F(1, 2))
        self.assertEqual(wave.cost, 6)
        self.assertEqual(wave.leaves, (2, 4))
        self.assertEqual(wave.mean, F(3, 4))
        for x, moment in zip(TILTS, wave.moments):
            self.assertEqual(moment, F(11, 16) + F(3, 16)*x**2 + F(1, 8)*x**3)

    def test_exponential_witness(self):
        p = bound(GAME, self.table, 31, repeat=10)
        self.assertLess(p, F(608, 1000))
        self.assertEqual(p**10, bound(GAME, self.table, 310, repeat=100))
        self.assertTrue(any(e.spread for row in self.table.values() for e in row))

    def test_reject_forgery_before_binding(self):
        row = self.table[2, 6]
        for changes in (dict(units=1), dict(action=123), dict(spread=4),
                        dict(action=True), dict(units=SCALE+1)):
            table = self.table.copy()
            table[2, 6] = (*row[:3], replace(row[3], **changes), *row[4:])
            with self.assertRaises(ValueError):
                run(GAME, table, 3, ROOT, PANEL, lambda *_: self.fail("callback ran"))
        with self.assertRaises(ValueError):
            bound(replace(GAME, survival=F(1, 4)), self.table, 3)
        with self.assertRaises(ValueError):
            bound(GAME, {}, 3)

    def test_closed_loop(self):
        def trial(fault):
            return run(GAME, self.table, 31, ROOT, PANEL, extend, repeat=10,
                       inspect=lambda d, p: {"a.py": fault})

        stalled, clean = trial(True), trial(False)
        self.assertEqual(stalled.progress, 0)
        self.assertEqual(stalled.final, ROOT)
        self.assertTrue(all(w.base == ROOT for w in stalled.waves))
        self.assertTrue(any(w.action for w in stalled.waves[10:]))
        self.assertNotEqual(stalled.waves[10].action, clean.waves[10].action)
        self.assertGreaterEqual(clean.progress, 31)
        self.assertLessEqual(max(stalled.work, clean.work), 140)
        self.assertLess(len(clean.waves), 40)
        for current, following in zip(clean.waves, clean.waves[1:]):
            self.assertEqual(current.chosen, following.base)

    def test_exact_failure(self):
        # Enumerate all latent arc outcomes for an actual run. The controller
        # decides which vertices to request and when to stop.
        game = replace(GAME, blocks=2, budget=7)
        table = certify(game)
        for target in (1, 2, 3):
            failure = F(0)
            for mask in range(16):
                ok = {ROOT: True}

                def build(parent, i):
                    self.assertLessEqual(i, 4)
                    e = extend(parent, i)
                    ok[e.saved] = ok[parent] and bool(mask & (1 << (i-1)))
                    return e

                result = run(game, table, target, ROOT, PANEL, build,
                             inspect=lambda d, paths: {"a.py": not ok[d]})
                self.assertLessEqual(result.work, 7)
                self.assertTrue(ok[result.final])
                if result.progress < target:
                    failure += F(2**mask.bit_count(), 3**4)
            self.assertGreater(failure, 0)
            self.assertLessEqual(failure, bound(game, table, target))

    def test_input_and_receipts(self):
        for actions in (((0,),), ((), (1,)), ((), (False,)), ((), (0,)*25)):
            with self.assertRaises(ValueError):
                certify(replace(GAME, actions=actions))
        with self.assertRaises(ValueError):
            bound(GAME, self.table, 1, repeat=False)
        game = Game(((), (0,)), F(1, 2), 2, 4)
        table = certify(game)
        with self.assertRaises(ValueError):
            run(game, table, 2, ROOT, PANEL, lambda p, i: Extension(i, p, "a"*64),
                inspect=lambda *_: {"a.py": False})
        with self.assertRaises(ValueError):
            run(game, table, 1, ROOT, PANEL, extend, inspect=lambda *_: {})
        idle = replace(game, budget=0)
        trial = run(idle, certify(idle), 1, ROOT, PANEL, extend)
        self.assertEqual((trial.work, trial.progress, trial.failure_bound), (0, 0, 1))
