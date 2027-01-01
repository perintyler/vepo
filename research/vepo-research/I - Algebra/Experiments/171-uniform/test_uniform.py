import unittest
from guards import Guard, Leaf, Plan, compose, put, move
from uniform import solve

A = Leaf(7, b'a')
B = Leaf(7, b'b')


class Uniform(unittest.TestCase):
    def test_branch_value(self):
        cases = [(put(b'a', v), compose(put(b'a', v), move(b'a', b'b'))) for v in (A, B)]
        x = solve(cases)
        self.assertEqual(x, move(b'a', b'b'))

    def test_inconsistent(self):
        self.assertIsNone(solve([(Plan(), put(b'a', v)) for v in (A, B)]))

    def test_no_copy(self):
        cases = []
        for v in (A, B):
            p = put(b'a', v)
            cases.append((p, compose(p, put(b'b', v))))
        self.assertIsNone(solve(cases))

    def test_scratch(self):
        cases = []
        for v in (A, B):
            ins = ((b'a/0', v), (b'a/1', v))
            out = ((b'a/2', v), (b'a/3', v))
            cases.append((Plan((b'a',), (), ins), Plan((b'a',), (), out)))
        self.assertIsNotNone(solve(cases))
        cases = [(Plan((b'a/0', b'a/1'), (), p.outputs), t) for p, t in cases]
        self.assertIsNone(solve(cases))
        assisted = [(Plan(p.roots+(b'b',), p.inputs, p.outputs),
                     Plan((b'a', b'b'), t.inputs, t.outputs)) for p, t in cases]
        self.assertIsNotNone(solve(assisted))
