"""Enumerate completions directly, independent of the receiver's proof."""
from collections import defaultdict
from itertools import permutations, product
import unittest

from row_hint import Answer, certify, encode, receive


def full(graph, tips, weights):
    # Floyd-Warshall on the full graph, with no prospective shortcuts.
    dist = {(v, w): 0 if v == w else 1 if w in graph[v] else 100
            for v in graph for w in graph}
    for u in graph:
        for v in graph:
            for w in graph:
                dist[v, w] = min(dist[v, w], dist[v, u] + dist[u, w])
    a, b = tips
    heads = tuple(v for v in tips if all(v == u or dist[u, v] == 100 for u in tips))

    def win(m, n):
        return min((v for v in graph if max(dist[a, v], dist[b, v]) < 100),
                   key=lambda v: (m * dist[a, v] + n * dist[b, v], v), default=None)

    return Answer(heads, win(1, 1) if len(heads) == 2 else None, win(*weights))


def completions():
    # Every labelled DAG on three vertices, plus optional edges to a fresh sink.
    seen = set()
    for order in permutations(range(3)):
        options = [(v, w) for j, v in enumerate(order) for w in (*order[:j], -1)]
        for bits in product((0, 1), repeat=len(options)):
            g = {i: [] for i in (-1, 0, 1, 2)}
            for take, (v, w) in zip(bits, options):
                if take:
                    g[v].append(w)
            edges = tuple(tuple(sorted(y)) for y in g.values())
            if edges not in seen:
                seen.add(edges)
                yield dict(zip(g, edges))


class Check(unittest.TestCase):
    def test_every_partial_dag(self):
        table = defaultdict(set)
        for graph in completions():
            for tips in permutations(range(3), 2):
                for weights in ((1, 1), (1, 3), (5, 1)):
                    result = full(graph, tips, weights)
                    for mask in range(8):
                        rows = tuple((v, graph[v]) for v in range(3) if mask >> v & 1)
                        if all(-1 not in ps for _, ps in rows):
                            table[tips, weights, rows].add(result)
        for (tips, weights, rows), possible in table.items():
            expected = next(iter(possible)) if len(possible) == 1 else None
            self.assertEqual(certify(dict(rows), tips, weights), expected,
                             (tips, weights, rows, possible))
        print("Partial DAG queries", len(table))

    def test_protocol(self):
        tips = (12, 14)
        graph = {12: (7, 9), 14: (9, 7), 7: (), 9: ()}
        frame = encode(tips, {v: graph[v] for v in tips})
        self.assertEqual(frame, b'\x0b\x00\x00')
        for weight in ((1, 1), (10 ** 400, 1)):
            self.assertEqual(receive(frame, tips, weight, graph.__getitem__, budget=2),
                             Answer(tips, 7, 7))
        for bad in (frame[:-1], frame + b'\0', frame[:2] + b'\x10',
                    frame[:2] + b'\x04', b'\x0c\0', b'\xff\xff', b''):
            self.assertIsNone(receive(bad, tips, (1, 1), graph.__getitem__, budget=2))
        for i in range(8 * len(frame)):
            flipped = bytearray(frame)
            flipped[i // 8] ^= 1 << (i % 8)
            self.assertIsNone(receive(bytes(flipped), tips, (1, 1), self.fail, budget=16383))
        self.assertIsNone(receive(frame, tips, (1, 1), self.fail, budget=1))
        with self.assertRaises(KeyError):
            receive(frame, tips, (1, 1), {}.__getitem__, budget=2)
        with self.assertRaises(ValueError):
            encode(tips, {9: ()})
        with self.assertRaises(ValueError):
            certify({12: (14,), 14: (12,)}, tips, (1, 1))
        with self.assertRaises(ValueError):
            receive(frame, tips, (0, 1), self.fail, budget=2)

    def test_one_row_and_stale_binding(self):
        tips = (1, 2)
        one = encode(tips, {1: (2,)})
        self.assertEqual(receive(one, tips, (1, 1), {1: (2,)}.__getitem__, budget=1),
                         Answer((1,), None, 2))
        self.assertIsNone(receive(one, tips, (1, 1), {1: (3,)}.__getitem__, budget=1))
        graph = {1: (3,), 2: (4,), 3: (), 4: ()}
        self.assertEqual(receive(encode(tips, graph), tips, (9, 1),
                                 graph.__getitem__, budget=4), Answer(tips, None, None))


if __name__ == '__main__':
    unittest.main()
