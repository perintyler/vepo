from itertools import combinations
import unittest

from two_change import decode, schedule


def history(n):
    return tuple(f"{i:064x}" for i in range(n))


def observe(waves, values, errors):
    return tuple(tuple(values[a] ^ values[b] ^ errors.get((a, b), 0)
                       for a, b in wave) for wave in waves)


class TwoChangeTests(unittest.TestCase):
    def test_disjoint(self):
        for n in range(8, 129):
            waves = schedule(history(n), max_pairs=3 * n)
            self.assertIn(len(waves), (4, 7))
            count = sum(map(len, waves))
            self.assertEqual(len(set().union(*waves)), count)
            for wave in waves:
                self.assertEqual(len(set().union(*wave)), 2 * len(wave))
                self.assertTrue(all(a < b for a, b in wave))
            if n >= 38:
                self.assertEqual(len(waves), 4)
                self.assertLessEqual(count, (12 * n + 6) // 7 + 2)

    def test_every_history(self):
        for n in (8, 9, 13, 14, 15, 16, 22, 38):
            h = history(n)
            waves = schedule(h, max_pairs=3 * n)
            # One lane for every admissible history modulo global complement.
            cuts = [()] + [(i,) for i in range(1, n)] + list(combinations(range(1, n), 2))
            gaps = tuple(sum(1 << j for j, t in enumerate(cuts) if i in t)
                         for i in range(1, n))
            values = {h[0]: 0}
            for i, gap in enumerate(gaps):
                values[h[i + 1]] = values[h[i]] ^ gap
            for wave in waves:
                errors = {pair: (1 << len(cuts)) - 1 for pair in wave}
                obs = observe(waves, values, errors)
                result = decode(h, obs, labels=len(cuts), max_work=60000)
                self.assertEqual(result.gap_masks, gaps)
                self.assertEqual(result.discrepancies, wave)

    def test_joint_errors(self):
        h = history(15)
        waves = schedule(h, max_pairs=27)
        a, b = [pair for wave in waves for pair in wave if h[0] in pair][:2]
        obs = observe(waves, dict.fromkeys(h, 0), {a: 1, b: 2})
        self.assertIsNone(decode(h, obs, labels=2, max_work=1760))
        for bit in range(2):
            one = tuple(tuple(x >> bit & 1 for x in wave) for wave in obs)
            self.assertIsNotNone(decode(h, one, labels=1, max_work=1760))

    def test_interleaving(self):
        h = history(22)
        waves = schedule(h, max_pairs=39)
        # Anchors at 0,3,6,... Two distinct blocks with one excursion each.
        values = dict.fromkeys(h, 0)
        values[h[1]] = values[h[5]] = 1
        obs = observe(waves, values, {})
        self.assertIsNone(decode(h, obs, labels=1, max_work=2624))

    def test_guard(self):
        h = history(8)
        waves = schedule(h, max_pairs=15)
        good = observe(waves, dict.fromkeys(h, 0), {})
        for ids, cap in ((h[:7], 15), (h, 14), (h + h[:1], 30), (h, True)):
            with self.assertRaises(ValueError):
                schedule(ids, max_pairs=cap)
        for bad in (good[:-1], list(good), ((0,),) + good[1:],
                    ((0, True, 0),) + good[1:], ((0, 2, 0),) + good[1:]):
            with self.assertRaises(ValueError):
                decode(h, bad, labels=1, max_work=896)
        for labels, cap in ((False, 896), (0, 896), (1, 895), (65, 1791)):
            with self.assertRaises(ValueError):
                decode(h, good, labels=labels, max_work=cap)
