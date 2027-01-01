from itertools import product
from random import Random
import unittest

from attached_inverse import observe, parse, satisfies
from attached_rules import fixed_points, order_rules, project, visibility
from order_blocks import Work


class AttachedTest(unittest.TestCase):
    def test_parallel_lines(self):
        rng = Random(535)
        w = Work()
        for _ in range(70):
            stream = [(j*rng.choice([-1, 1]), b"common\n"*rng.randint(0, 5)+bytes([j])+b"\n")
                      for j in range(1, rng.randint(2, 9))]
            stream.insert(rng.randrange(len(stream)), (0, b"\x00\n"))
            for x in product([False, True], repeat=len(stream)-1):
                model = dict(enumerate(x, 1))
                buf = b"".join(b for g, b in stream if not g or model[abs(g)] == (g > 0))
                self.assertEqual(parse(stream, buf, w), model)
                for bad in (buf+b"bad\n", buf[:-1]):
                    with self.assertRaises(ValueError):
                        parse(stream, bad, w)
        with self.assertRaises(ValueError):
            parse([(1, b"x"), (0, b"y\n")], b"xy\n", w)

    def test_projection(self):
        rng = Random(536)
        w = Work()
        for _ in range(200):
            n = rng.randint(2, 7)
            variables = set(range(1, n+1))
            hidden = set(rng.sample(sorted(variables), rng.randint(0, n)))
            clauses = [tuple(sorted([a, -b])) for a, b in
                       (rng.sample(sorted(variables), 2) for _ in range(rng.randint(0, 10)))]
            rows, archive = project(hidden, clauses, w)
            visible = sorted(variables-hidden)
            accepted = set()
            for x in product([False, True], repeat=n):
                model = dict(enumerate(x, 1))
                if all(satisfies(c, model) for c in clauses):
                    accepted.add(tuple(model[i] for i in visible))
            for x in product([False, True], repeat=len(visible)):
                model = dict(zip(visible, x))
                ok = all(satisfies(c, model) for c in rows)
                self.assertEqual(ok, x in accepted)
                if ok:
                    for i, positive in reversed(archive):
                        model[i] = False
                        model[i] = any(not satisfies(c, model) for c in positive)
                    self.assertTrue(all(satisfies(c, model) for c in clauses))

    def test_attachment(self):
        root = "crates/a/src/lib.rs"
        child = "crates/a/src/b.rs"
        sibling = "crates/a/src/c.rs"
        files = {root: b"mod b;\nmod b;\n", child: b"fn b() {}\n", sibling: b"c"}
        self.assertEqual(observe(files, files, Work()), {root: files[root], child: files[child]})
        with self.assertRaises(ValueError):
            observe(files, {root: files[root]}, Work())

    def test_normal_forms(self):
        root = "crates/a/src/lib.rs"
        occ = {1: [root], 2: [root], 3: ["a"], 4: ["a"], 5: ["b"], 6: ["b"]}
        edges = {"a": [(root, 1)], "b": [("a", -3)]}
        active, gates, dag, hide = visibility(occ, edges, 6)
        rows = [(3, -2), (3, 4, 2), (-4, 5), (2, -5, 6)]
        steps = order_rules(rows, dag, hide, Work())
        canonical = fixed_points(rows, active, gates, steps)
        images, unique = set(), []
        for x in product([False, True], repeat=6):
            m = dict(enumerate(x, 1))
            for i, row in gates.items():
                m[i] = satisfies(row, m)
            if all(satisfies(c, m) for c in rows):
                obs = x[:2] if not x[0] else x[:4] if x[2] else x
                images.add(obs)
                if all(satisfies(c, m) for c in canonical):
                    unique.append(obs)
        self.assertEqual(sorted(images), sorted(unique))

    def test_cycle(self):
        active, gates, dag, hide = visibility(
            {1: ["crates/a/src/lib.rs"], 2: ["x"], 3: ["x"]},
            {"x": [("crates/a/src/lib.rs", 1)]}, 3)
        with self.assertRaises(ValueError):
            order_rules([(2, -3), (-2, 3)], dag, hide, Work())
