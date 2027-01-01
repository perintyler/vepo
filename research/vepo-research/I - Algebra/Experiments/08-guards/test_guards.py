"""Independent step interpreter and bounded differential checks."""
import unittest
from itertools import combinations, product
from collections import Counter

from guards import Guard, Leaf, Plan, apply, compile_edits, compose, delete, move, put, separate, undo

A, B, X, Y, U, V = b'a', b'b', b'a/x', b'a/y', b'b/u', b'b/v'
F, G = Leaf(0o100644, b'1'), Leaf(0o100755, b'1')
W, P, Z = Guard.ANY, Guard.PRESENT, Guard.ABSENT


def trees():
    def branch(top, left, right):
        yield {top: F}
        yield {top: G}
        for x, y in product((None, F, G), repeat=2):
            yield {p: v for p, v in [(left, x), (right, y)] if v}
    for l, r in product(branch(A, X, Y), branch(B, U, V)):
        yield l | r


def stepwise(tree, edits):
    current = tree.copy()
    for i, (path, test, action) in enumerate(edits):
        old = current.pop(path, None)
        if test is P and not old or test is Z and old or isinstance(test, Leaf) and old != test:
            return i, 'guard'
        if action is None:
            continue
        if isinstance(action, bytes):
            path, action = action, old
            if path in current:
                return i, 'occupied'
        if any(q.startswith(path + b'/') or path.startswith(q + b'/') for q in current):
            return i, 'shape'
        current[path] = action
    return current


def atom(edit):
    path, test, action = edit
    if action is None:
        return delete(path, test)
    if isinstance(action, bytes):
        return move(path, action, test)
    return put(path, action, test)


def diagnosed(plan, tree, edits):
    out = apply(plan, tree)
    if out is None:
        failure = stepwise(tree, edits)
        assert isinstance(failure, tuple)
        return failure
    return out


class TestGuards(unittest.TestCase):
    def test_regressions(self):
        self.assertEqual(compile_edits([move(A, X), move(X, A)]),
                         compile_edits([move(A, Y), move(Y, A)]))
        loop = compile_edits([move(A, U), move(U, A)])
        self.assertEqual(loop.updates(), ())
        self.assertIsNone(apply(loop, {A: F, U + b'/old': G}))
        self.assertEqual(apply(loop, {A: F, V: G}), {A: F, V: G})
        self.assertNotEqual(compose(put(A, F), delete(A)), compose(put(A, F, Z), delete(A)))
        self.assertIsNone(compose(move(A, B, G), delete(B, F)))
        self.assertEqual(compose(move(A, B), delete(B, F)),
                         compose(move(A, B, F), delete(B)))
        self.assertEqual(compose(put(A, F), put(A, F)), put(A, F))
        self.assertNotEqual(compose(put(A, F), put(X, G)), Plan())
        link = Leaf(0o120000, b'1')
        self.assertIsNone(apply(put(A, F, G), {A: link}))
        self.assertEqual(apply(move(A, X), {A: link}), {X: link})
        with self.assertRaises(ValueError):
            move(A, A)
        with self.assertRaises(ValueError):
            put(b'a//b', F)

    def test_all(self):
        alphabet = [(A,W,F),(A,Z,G),(A,P,G),(A,F,None),(B,G,F),(B,P,None),
                    (X,W,G),(X,P,None),(X,Z,F),(A,P,X),(X,P,A),(A,P,B),
                    (B,P,A),(B,F,X),(X,P,B),(Y,W,G),(U,P,B),(V,G,None)]
        nodes = list(trees())
        self.assertEqual(len(nodes), 121)
        counts = Counter()
        forms = set()
        for n in range(4):
            for edits in product(alphabet, repeat=n):
                parts = list(map(atom, edits))
                plan = compile_edits(parts)
                if n == 3:
                    self.assertEqual(plan, compose(parts[0], compose(*parts[1:])))
                forms.add(plan)
                counts['histories'] += 1
                if n == 2:
                    reverse = compose(parts[1], parts[0])
                    if plan == reverse and plan is not None:
                        counts['commute_nonempty'] += 1
                    if plan != reverse:
                        counts['noncommute'] += 1
                for tree in nodes:
                    oracle = stepwise(tree, edits)
                    actual = diagnosed(plan, tree, edits)
                    self.assertEqual(actual, oracle)
                    if isinstance(actual, tuple):
                        counts['reject'] += 1
                        continue
                    counts['accept'] += 1
                    saved = {p: tree.get(p) for p in plan.lost()}
                    self.assertEqual(undo(plan, actual, saved), tree)
        for form in forms:
            self.assertIsNone(separate(form, form))
        for left, right in combinations(forms, 2):
            tree = separate(left, right)
            self.assertIsNotNone(tree)
            self.assertFalse(any(p.startswith(q + b'/') for p in tree for q in tree))
            self.assertNotEqual(apply(left, tree), apply(right, tree))
            counts['separations'] += 1
        print(dict(counts), 'forms including failure', len(forms))


if __name__ == '__main__':
    unittest.main()
