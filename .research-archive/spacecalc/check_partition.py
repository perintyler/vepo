"""Independent local correctness checks. Run python3 -B check_partition.py."""

from bisect import bisect_left
from math import comb
from random import Random
import unittest

from partition import Cursor, freeze, split, take
from queries import best_at_distance, distances, moments, opposite, pairs, rank, select, top_five


def binding(n):
    return ("target", "verifier", "environment", *(f"delta-{i}" for i in range(n)))


def severity(labels):
    if "F" in labels:
        return "F"
    if "U" in labels:
        return "U"
    return "P"


def factor_value(mask, scope, table):
    bits = "".join(str((mask >> bit) & 1) for bit in reversed(scope))
    return table[int(bits or "0", 2)]


def drain(space, cursor):
    masks = []
    while (entry := take(space, cursor)) is not None:
        mask, cursor = entry
        masks.append(mask)
    return masks


class PlannerChecks(unittest.TestCase):
    def check_small(self, n, factors, weights, origins):
        space = freeze(binding(n), n, factors)
        initial, graph = space.graph
        passing = []
        self.assertEqual(initial, severity([table for scope, table in factors if not scope]))
        self.assertEqual(len(graph), n)
        for mask in range(1 << n):
            expected_labels = [factor_value(mask, scope, table) for scope, table in factors]
            if severity(expected_labels) == "P":
                passing.append(mask)

            vertex = 0
            for bit, edges in enumerate(graph):
                chosen = (mask >> bit) & 1
                edge, = (edge for edge in edges if edge[0] == vertex and edge[2] == chosen)
                _, vertex, _, label = edge
                closed = [
                    factor_value(mask, scope, table)
                    for scope, table in factors if scope and max(scope) == bit
                ]
                self.assertEqual(label, severity(closed))
            self.assertEqual(vertex, 0)

        self.assertEqual(space.count, len(passing))
        self.assertEqual(
            [select(space.graph, index) for index in range(space.count)],
            passing,
        )
        for index in (-10**30, -1, space.count, space.count + 10**30):
            self.assertIsNone(select(space.graph, index))

        utility = {
            mask: sum(weight for bit, weight in enumerate(weights) if mask & (1 << bit))
            for mask in passing
        }
        ordered = sorted(passing, key=lambda mask: (-utility[mask], mask))
        self.assertEqual(top_five(space.graph, weights), tuple(ordered[:5]))
        self.assertEqual(
            moments(space.graph, weights),
            (sum(utility.values()), sum(value ** 2 for value in utility.values())),
        )
        self.assertEqual(
            pairs(space.graph),
            tuple(
                tuple(sum((mask & bits) == bits for mask in passing)
                      for bits in ((1 << i) | (1 << j) for j in range(n)))
                for i in range(n)
            ),
        )
        for origin in origins:
            buckets = [[] for _ in range(n + 1)]
            for mask in ordered:
                buckets[(mask ^ origin).bit_count()].append(mask)
            self.assertEqual(rank(space.graph, origin), bisect_left(passing, origin))
            self.assertEqual(distances(space.graph, origin), tuple(map(len, buckets)))
            self.assertEqual(
                best_at_distance(space.graph, weights, origin),
                tuple(bucket[0] if bucket else None for bucket in buckets),
            )
            self.assertEqual(
                opposite(space.graph, weights, origin),
                tuple(
                    max((utility[mask] for mask in passing if (mask ^ origin) & (1 << bit)),
                        default=None)
                    for bit in range(n)
                ),
            )

    def test_small_queries_and_frontier(self):
        large = 2 ** 105
        cases = [
            (0, [], []),
            (0, [((), "U")], []),
            (0, [((), "U"), ((), "F")], []),
            (3, [((), "U"), ((1,), "FP")], [0, 0, 0]),
            (4, [((1,), "UP")], [-large, 3, 0, large]),
            (5, [((4, 0, 2), "PPUPPFPP"), ((0,), "PP"), ((0,), "PP")],
             [-large, 0, large, 0, -1]),
            (5, [((4, 1), "PPPF"), ((0, 3, 1), "UPPPPFPP"), ((2,), "PU")],
             [-5, -5, -5, -5, -5]),
            (5, [((0,), "PF"), ((0,), "UP")], [1, 0, -1, 0, 0]),
            (6, [], [0] * 6),
        ]
        for n, factors, weights in cases:
            with self.subTest(n=n, factors=factors):
                self.check_small(n, factors, weights, range(1 << n))

        random = Random(41380)
        for example in range(60):
            n = random.randint(1, 7)
            factors = []
            for _ in range(random.randrange(10)):
                scope = tuple(random.sample(range(n), random.randint(1, min(n, 4))))
                table = "".join(random.choices("PPPPPUF", k=1 << len(scope)))
                factors.append((scope, table))
            weights = random.choices([-large, -2, -1, 0, 0, 1, 2, large], k=n)
            origins = {0, (1 << n) - 1, *(random.randrange(1 << n) for _ in range(4))}
            with self.subTest(example=example):
                self.check_small(n, factors, weights, origins)

    def test_every_small_interval_and_resume(self):
        factors = [((2, 0), "PUPP"), ((3, 1), "FPPP")]
        passing = [
            mask for mask in range(16)
            if all(factor_value(mask, scope, table) == "P" for scope, table in factors)
        ]
        space = freeze(binding(4), 4, factors)
        self.assertEqual(space.count, len(passing))
        for start in range(space.count + 1):
            for stop in range(start, space.count + 1):
                cursor = Cursor(space, start, stop)
                for workers in (1, 2, 3, 5, len(passing) + 2):
                    with self.subTest(start=start, stop=stop, workers=workers):
                        parts = split(cursor, workers)
                        self.assertEqual(len(parts), workers)
                        self.assertEqual(parts[0].next_rank, start)
                        self.assertEqual(parts[-1].stop, stop)
                        self.assertTrue(all(a.stop == b.next_rank for a, b in zip(parts, parts[1:])))
                        sizes = [part.stop - part.next_rank for part in parts]
                        self.assertLessEqual(max(sizes) - min(sizes), 1)
                        visited = []
                        for part in parts:
                            entry = take(space, part)
                            if entry is None:
                                self.assertEqual(part.next_rank, part.stop)
                                continue
                            mask, after = entry
                            self.assertEqual(after, Cursor(space, part.next_rank + 1, part.stop))
                            self.assertEqual(take(space, part), entry)
                            visited.append(mask)
                            for piece in split(after, 3):
                                visited.extend(drain(space, piece))
                        self.assertEqual(visited, passing[start:stop])

    def test_binding_and_interval_validation(self):
        factors = [((0,), "PU")]
        space = freeze(binding(2), 2, factors)
        cursor = Cursor(space, 0, space.count)
        equivalent = freeze(tuple(list(binding(2))), 2, list(factors))
        self.assertEqual(take(equivalent, cursor), take(space, cursor))
        for position in range(len(space.binding)):
            changed = list(space.binding)
            changed[position] += "-changed"
            with self.assertRaises(ValueError):
                take(freeze(tuple(changed), 2, factors), cursor)
        reordered = space.binding[:3] + space.binding[:2:-1]
        with self.assertRaises(ValueError):
            take(freeze(reordered, 2, factors), cursor)
        changed_graph = freeze(space.binding, 2, [((0,), "UP")])
        self.assertEqual(changed_graph.count, space.count)
        with self.assertRaises(ValueError):
            take(changed_graph, cursor)
        for malformed in (binding(1), list(space.binding), ("",) + space.binding[1:]):
            with self.assertRaises(ValueError):
                freeze(malformed, 2, factors)
        for start, stop in ((-1, 1), (0, 3), (2, 1), (False, 1), (0, True), (0.0, 1)):
            invalid = Cursor(space, start, stop)
            with self.assertRaises(ValueError):
                split(invalid, 1)
            with self.assertRaises(ValueError):
                take(space, invalid)
        for workers in (0, -1, True, 1.0):
            with self.assertRaises(ValueError):
                split(cursor, workers)

    def test_count_and_resume_across_high_rank_boundary(self):
        n = 128
        space = freeze(binding(n), n, [])
        self.assertEqual(space.count, 1 << n)
        start = (1 << 127) - 4
        stop = start + 11
        parts = split(Cursor(space, start, stop), 7)
        self.assertEqual([mask for part in parts for mask in drain(space, part)],
                         list(range(start, stop)))
        self.assertEqual(take(space, Cursor(space, space.count - 1, space.count))[0],
                         space.count - 1)
        for origin in (0, start, stop, space.count - 1):
            self.assertEqual(rank(space.graph, origin), origin)
        self.assertIsNone(select(space.graph, space.count))

    def test_width_five_with_analytic_answers(self):
        n = 128
        block_count = 21
        block_size = 6
        free_bits = n - block_count * block_size
        factors = [
            (tuple(reversed(range(bit, bit + block_size))), "P" + "UF" * 31 + "P")
            for bit in range(0, block_count * block_size, block_size)
        ]
        factors.extend([factors[0]] * (512 - block_count))
        space = freeze(binding(n), n, factors)
        total = 1 << (block_count + free_bits)
        self.assertEqual(space.count, total)
        self.assertEqual(max(len(edges) for edges in space.graph[1]), 64)

        def expand(compressed):
            mask = (compressed >> block_count) << (block_count * block_size)
            for block in range(block_count):
                if compressed & (1 << block):
                    mask |= ((1 << block_size) - 1) << (block * block_size)
            return mask

        for index in (0, 1, 2, 17, total // 2 - 1, total // 2, total - 1):
            mask = expand(index)
            self.assertEqual(select(space.graph, index), mask)
            self.assertEqual(rank(space.graph, mask), index)
            if mask + 1 < 1 << n:
                self.assertEqual(rank(space.graph, mask + 1), index + 1)

        weights = [0] * n
        distribution = [0] * (n + 1)
        by_distance = [None] * (n + 1)
        for blocks in range(block_count + 1):
            for free in range(free_bits + 1):
                distance = block_size * blocks + free
                distribution[distance] = comb(block_count, blocks) * comb(free_bits, free)
                compressed = (1 << blocks) - 1
                compressed |= ((1 << free) - 1) << block_count
                by_distance[distance] = expand(compressed)
        self.assertEqual(distances(space.graph, 0), tuple(distribution))
        self.assertEqual(best_at_distance(space.graph, weights, 0), tuple(by_distance))
        self.assertEqual(top_five(space.graph, weights), tuple(map(expand, range(5))))
        self.assertEqual(opposite(space.graph, weights, 0), (0,) * n)
        self.assertEqual(moments(space.graph, weights), (0, 0))
        groups = [bit // block_size for bit in range(block_count * block_size)]
        groups.extend(range(block_count, block_count + free_bits))
        self.assertEqual(
            pairs(space.graph),
            tuple(tuple(total // (2 if i == j else 4) for j in groups) for i in groups),
        )


if __name__ == "__main__":
    unittest.main()
