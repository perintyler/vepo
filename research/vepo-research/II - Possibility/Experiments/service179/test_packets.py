"""Exact oracles for selection, pricing and reconstruction."""

from pathlib import Path
from random import Random
from unittest import TestCase, skipUnless

from packet_codec import Book, Codec, Reader
from packet_costs import Budget, bill, both_starts, difference, ranks
from query_packets import compile_packets, plan, rows, trace
from trace_model import PACKAGES


class TestPacketCosts(TestCase):
    def test_joint_and_signed(self):
        random = Random(17901)
        for _ in range(60):
            n = random.randrange(1, 9)
            left, right = ([(random.randrange(1, 11), random.randrange(1 << n))
                            for _ in range(random.randrange(12))] for _ in range(2))
            actual, _ = both_starts(n, left, right)
            winners = [[] for _ in range(n+1)]
            gaps = []
            for m in range(1 << n):
                a, b = bill(left, m), bill(right, m)
                winners[m.bit_count()].append((min(a, b), m))
                gaps.append(a - b)
            for row, choices in zip(actual, winners, strict=True):
                v, first = min(choices)
                self.assertEqual(row, (v, sum(u == v for u, _ in choices), first))
            for (v, m), expected in zip(difference(left, right, Budget()),
                                       (min(gaps), max(gaps)), strict=True):
                self.assertEqual(v, expected)
                self.assertEqual(v, gaps[m])

    def test_distinct_and_free(self):
        both = [(3, 3)]
        table, _ = both_starts(3, both, both)
        self.assertEqual(table, [(0, 1, 0), (0, 1, 4), (3, 3, 3), (3, 1, 7)])
        disjoint, _ = both_starts(2, [(5, 1)], [(6, 2)])
        self.assertEqual(disjoint[1], (0, 2, 1))

    def test_strict_price_and_limits(self):
        for invalid in [[(0, 1)], [(-1, 1)], [(1, 2)]]:
            with self.assertRaises(ValueError):
                ranks(1, invalid, Budget())
        with self.assertRaises(OverflowError):
            ranks(1025, [], Budget())
        with self.assertRaises(OverflowError):
            ranks(3, [(2, 1)], Budget(states=20_000))

    def test_escape(self):
        book = Book([b"foo"])
        buf = book.encode(b"foo") + book.encode(b"bar")
        self.assertEqual(len(buf), 11)
        self.assertEqual(list(Reader(buf).rest(book.get)), [b"foo", b"bar"])
        with self.assertRaises(ValueError):
            list(Reader(buf[:-1]).rest(book.get))


native = Path("/opt/homebrew/lib/libzstd.dylib").is_file()
archives = all(list(Path.home().glob(f".cargo/registry/cache/*/{p}.crate")) for p in PACKAGES)


@skipUnless(native, "requires local Zstandard")
class TestReply(TestCase):
    def test_copy_delete_and_literals(self):
        x, y, z = (b"x", "a"), (b"y", "b"), (b"z", "c")
        a, b = ((b"one",), ()), ((b"two", b"two"), (b"z",))
        local = [{x: a, y: a}, {x: b}]
        codec = Codec(local, ["a", "b"])
        target = {x: b, z: a}
        data = codec.encode(0, [x, y, z], target, Budget())
        self.assertEqual(codec.receive(bytes([0]) + data), target)
        self.assertEqual(local[0], {x: a, y: a})

    @skipUnless(archives, "requires pinned parser archives")
    def test_new_edge_and_literal_spelling(self):
        p = "crates/vepo-cli/src/main.rs"
        local = {p: b"fn main(){f();} fn f(){g();}"}
        target = {p: local[p] + b" fn entry(){fresh();}",
                  "crates/lib/src/lib.rs": b"fn g(){} fn fresh(){}"}
        work = Budget()
        model = compile_packets([local, local, target], work)
        refs = ["00"*20, "01"*20, "02"*20]
        old = rows(model[-1].local[0])
        self.assertEqual(set(trace(old, [b"f"], work)), {b"f"})
        answer = plan(model, refs, work, names=["f"], records=True)["answer"]
        self.assertEqual(answer["reached"], 2)
        self.assertEqual(answer["records"]["f"][p]["calls"], ["g"])
        self.assertEqual(plan(model, refs, work, names=["fresh"])["answer"]["request"], 74)
        self.assertEqual(plan(model, refs, work, limit=64)["rank"], 0)
        with self.assertRaises(ValueError):
            plan(model, refs, work, names=["f", "f"])
        with self.assertRaises(ValueError):
            plan(model, refs, work, limit=63)
