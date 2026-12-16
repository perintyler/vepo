"""Untimed differential checks against flat bytes. No mounts or real repository writes."""
import random
import unittest
from dataclasses import replace
from itertools import permutations
from pieces import (Branch, Indexed, Leaf, Source, Task, Version, Stale, lines, matches,
                    ranges, read, size, span, splice)


class Tests(unittest.TestCase):
    def validate(self, t):
        if not t:
            return
        if isinstance(t, Leaf):
            self.assertEqual(t.height, 1)
            self.assertGreater(t.size, 0)
            self.assertEqual(read(t).count(b"\n"), t.lines)
            return
        self.assertIsInstance(t, Branch)
        self.assertLessEqual(abs(t.left.height - t.right.height), 1)
        self.assertEqual(t.height, max(t.left.height, t.right.height) + 1)
        self.assertEqual(t.size, t.left.size + t.right.size)
        self.assertEqual(t.lines, t.left.lines + t.right.lines)
        self.validate(t.left)
        self.validate(t.right)

    def test_read_only_requested_buffers(self):
        checkout = bytearray(b"let count = 41;\nreturn count;\n")
        base = Source.pin("original", checkout)
        old = span(base)
        edited = splice(old, 12, 14, b"100")
        checkout[:] = b"host has moved"
        self.assertEqual(read(old), base.data)
        self.assertEqual(read(edited, 10, 16), b"= 100;")
        self.assertEqual([(s.label, a, b) for s, a, b in ranges(edited, 10, 16)],
                         [("original", 10, 12), ("edit", 0, 3), ("original", 14, 15)])
        self.assertEqual(lines(edited, 2, 2), (b"return count;\n", 2))
        self.assertEqual(list(matches(edited, b"= 100;")), [10])
        self.assertEqual(list(matches(edited, b"count")), [4, 24])

    def test_preserved_fork_and_rename(self):
        old = Version("a", span(Source.pin("A", b"abc")), True)
        parent = Task(old)
        old = parent.head
        child = parent.fork()
        changed = child.edit(child.head, 1, 2, b"xy")
        renamed = child.rename(changed, "b")
        self.assertIs(renamed.body, changed.body)
        self.assertTrue(renamed.executable)
        self.assertEqual(read(parent.head.body), b"abc")
        self.assertEqual(read(child.head.body), b"axyc")
        parent.edit(old, 0, 1, b"X")
        with self.assertRaises(Stale):
            parent.restore(old, renamed)
        self.assertEqual(read(parent.head.body), b"Xbc")
        self.assertEqual(read(child.head.body), b"axyc")
        parent.restore(parent.head, old)
        with self.assertRaises(Stale):
            parent.edit(old, 0, 1, b"T")

    def test_concurrent_proposals(self):
        old = Version("a", span(Source.pin("A", b"aaa")))
        for order in permutations(range(3)):
            parent = Task(old)
            proposals = [parent.prepare(parent.head, i, i+1, b"X") for i in order]
            parent.publish(proposals[0])
            for other in proposals[1:]:
                with self.assertRaises(Stale):
                    parent.publish(other)
            self.assertIs(parent.head.body, proposals[0].result.body)

    def test_byte_and_line_boundaries(self):
        for data in (b"", b"\n", b"\r\n\n", "😀é\nx".encode(), b"\0\xff", b"aaa"):
            for i in range(len(data) + 1):
                for j in range(i, len(data) + 1):
                    for add in (b"", b"\n", b"\r", b"xy", b"\n\n"):
                        t = splice(span(Source.pin("base", data)), i, j, add)
                        flat = data[:i] + add + data[j:]
                        self.validate(t)
                        self.assertEqual(read(t), flat)
                        rows = flat.split(b"\n")
                        rows = [s + b"\n" for s in rows[:-1]] + ([rows[-1]] if rows[-1] else [])
                        for n in range(1, len(rows) + 3):
                            self.assertEqual(lines(t, n, n+1), (b"".join(rows[n-1:n+1]), len(rows)))

    def test_against_flat_bytes(self):
        rng = random.Random(20261216)
        flat = b"aaaaab\n"
        t = span(Source.pin("base", flat))
        held = []
        for i in range(500):
            a = rng.randrange(len(flat) + 1)
            b = min(len(flat), a + rng.randrange(4))
            add = rng.choice([b"a", b"xy", b"aba", b"", b"\r\n", b"\xff\x00", b"abcab"])
            held.append((t, flat))
            t = splice(t, a, b, add)
            flat = flat[:a] + add + flat[b:]
            self.validate(t)
            self.assertEqual(read(t), flat)
            left = rng.randrange(len(flat) + 1)
            right = rng.randrange(left, len(flat) + 1)
            self.assertEqual(read(t, left, right), flat[left:right])
            needle = rng.choice([b"aa", b"ab", b"abcab", b"\n", b"\r\n", b"aaab"])
            hits = []
            pos = 0
            while (pos := flat.find(needle, pos)) >= 0:
                hits.append(pos)
                pos += len(needle)
            self.assertEqual(list(matches(t, needle)), hits)
        for old, expected in held:
            self.assertEqual(read(old), expected)

    def test_direct_checkout_ranges_verified_against_pinned_base(self):
        pinned = Source.pin("A", b"0000111122223333")
        host = bytearray(pinned.data)
        trace = []

        def checkout(a, b):
            trace.append(("checkout", a, b))
            return memoryview(host)[a:b]

        def original(a, b):
            trace.append(("original", a, b))
            return pinned.data[a:b]

        t = span(Indexed.index(pinned, 4, checkout, original))
        u = splice(t, 4, 8, b"xy")
        self.assertEqual(trace, [])
        self.assertEqual(read(u, 4, 6), b"xy")
        self.assertEqual(trace, [])
        self.assertEqual(read(u, 3, 7), b"0xy2")
        self.assertEqual(trace, [("checkout", 0, 4), ("checkout", 8, 12)])
        trace.clear()
        host[11] = ord("Z")  # Same length. Even a change outside requested bytes is detected.
        self.assertEqual(read(u, 6, 7), b"2")
        self.assertEqual(trace, [("checkout", 8, 12), ("original", 8, 12)])
        self.assertEqual(list(matches(u, b"0xy22")), [3])
        host[:] = b""
        self.assertEqual(read(u), b"0000xy22223333")
        damaged = span(Indexed.index(pinned, 4, checkout, lambda a, b: b"bad!"))
        with self.assertRaises(OSError):
            read(damaged, 3, 4)

    def test_reject_bad_offsets(self):
        t = span(Source.pin("A", b"abc"))
        for a, b in [(-1, 2), (0, 4), (2, 1)]:
            with self.assertRaises(ValueError):
                splice(t, a, b, b"x")
            with self.assertRaises(ValueError):
                read(t, a, b)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    result = unittest.TestResult()
    for case in suite:
        case.run(result)
        if result.wasSuccessful():
            print("PASS", case.id())
        else:
            print("FAILED", case.id(), (result.errors + result.failures)[-1][1])
            raise SystemExit(1)
    print("All", result.testsRun, "checks passed")

