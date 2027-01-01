from collections import defaultdict
from fractions import Fraction
from itertools import combinations
import unittest

from triple_setup import _sample_cell, profiles, run


NAMES = tuple(f"path{i}.py" for i in range(10))
DELTA = "a" * 64


class NeedDraw(Exception):
    pass


class TripleSetupTests(unittest.TestCase):
    def test_hull_oracle(self):
        for h in range(2, 7):
            for r in range(3 * h + 1):
                q = Fraction(r * (r - 1), 3 * h - 1)
                points = []
                for k in range(h + 1):
                    for d in range(h - k + 1):
                        if 0 <= r - 3*k - 2*d <= h - k - d:
                            points.append((3*k + d, k))
                candidates = [k for p, k in points if p == q]
                candidates.extend(k + (v-k)*(q-p)/(u-p) for p, k in points
                                  for u, v in points if p < q < u)
                menu = profiles(h, r)
                self.assertLessEqual(len(menu), 2)
                self.assertEqual(sum(w for w, _ in menu), 1)
                for w, hits in menu:
                    self.assertGreater(w, 0)
                    self.assertGreaterEqual(min(hits), 0)
                    self.assertEqual(sum(hits), h)
                    self.assertEqual(sum(i*v for i, v in enumerate(hits)), r)
                self.assertEqual(sum(w*(x[2]+3*x[3]) for w, x in menu), q)
                self.assertEqual(sum(w*x[3] for w, x in menu), min(candidates))

    def test_all_local_draws(self):
        cell = tuple(NAMES[i:i+3] for i in (1, 4, 7))
        count = 0
        for included in (False, True):
            mass = defaultdict(Fraction)
            pending = [((), Fraction(1))]
            while pending:
                count += 1
                self.assertLess(count, 2500)
                prefix, weight = pending.pop()
                draws = iter(prefix)

                def choose(limit):
                    try:
                        return next(draws)
                    except StopIteration:
                        raise NeedDraw(limit)

                try:
                    hits = _sample_cell(cell, 5-int(included), choose)
                except NeedDraw as need:
                    limit = need.args[0]
                    pending.extend((prefix+(j,), weight/limit) for j in range(limit))
                    continue
                if included:
                    hits.add(NAMES[0])
                self.assertEqual(len(hits), 5)
                mass[frozenset(hits)] += weight
            self.assertEqual(sum(mass.values()), 1)
            for pair in combinations(NAMES, 2):
                risk = sum(w for x, w in mass.items() if len(x.intersection(pair)) == 1)
                self.assertEqual(risk, Fraction(5, 9))
            attack = {NAMES[0], cell[0][0]}
            self.assertEqual(sum(w for x, w in mass.items() if len(x & attack) == 1),
                             Fraction(5, 9))

    def test_binding_boundary(self):
        events = []
        chosen = set()

        def draw(limit):
            events.append(limit)
            return limit-1

        def bind(setup):
            self.assertEqual(events, [2, 9, 8, 7, 6, 5, 4, 3, 2])
            self.assertTrue(setup.included)
            chosen.add(setup.anchor)
            events.append("bind")
            return DELTA

        def check(delta, batch):
            self.assertEqual(delta, DELTA)
            self.assertIn("bind", events)
            return {name: name in chosen for name in batch}

        setup, delta, result = run(NAMES, bind, inspect=check, draw=draw, error=Fraction(5, 9))
        self.assertEqual(delta, DELTA)
        self.assertEqual(result.faults, chosen)
        self.assertEqual(len(result.unchecked), 5)
        self.assertEqual(setup.touched(result.batches[0]),
                         tuple(t for t in setup.cells[0] if set(t) - result.unchecked))

    def test_multiple_cells_and_extra_names(self):
        names = tuple(map(str, range(22)))
        setup, _, result = run(names, lambda x: DELTA, error=1, draw=lambda n: 0,
                               inspect=lambda d, batch: dict.fromkeys(batch, False))
        self.assertEqual(setup.leftovers, names[-3:])
        self.assertEqual(len(setup.cells), 2)
        self.assertFalse(setup.included)
        self.assertEqual(list(map(len, result.batches)), [11, 11])
        self.assertEqual(set().union(*result.batches), set(names))
        self.assertFalse(result.unchecked)

    def test_default_and_rejections(self):
        check = lambda d, b: dict.fromkeys(b, True)
        _, _, result = run(NAMES, lambda x: DELTA, inspect=check,
                           draw=lambda m: self.fail("unexpected draw"))
        self.assertEqual(result.batches, (NAMES,))
        self.assertEqual(result.faults, set(NAMES))
        for options in ({"triples": 1}, {"error": .8}, {"error": 1, "draw": lambda m: m}):
            with self.assertRaises(ValueError):
                run(NAMES, lambda x: DELTA, inspect=check, **options)
        with self.assertRaises(ValueError):
            run(NAMES, lambda x: "branch", inspect=check)
        with self.assertRaises(ValueError):
            run(NAMES, lambda x: DELTA, inspect=lambda d, b: {})
