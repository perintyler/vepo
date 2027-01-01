import random
import unittest

from B import frontier


def enumerate_paths(graph, budget):
    constant, layers = graph
    outcomes = []
    for mask in range(1 << len(layers)):
        state, cost, value = 0, 0, 0
        verdicts = {constant}
        for bit, edges in enumerate(layers):
            choice = (mask >> bit) & 1
            edge = next(item for item in edges if item[0] == state and item[2] == choice)
            _, state, _, verdict, charge, gain = edge
            cost += charge
            value += gain
            verdicts.add(verdict)
        if verdicts == {"P"} and cost <= budget:
            outcomes.append((cost, value, mask))
    return tuple(sorted(
        point for point in outcomes
        if not any(c <= point[0] and v >= point[1]
                   and (c < point[0] or v > point[1] or m < point[2])
                   for c, v, m in outcomes)
    ))


def random_graph(rng, n):
    sources = [0]
    layers = []
    for bit in range(n):
        pool = [0] if bit == n - 1 else rng.sample(range(10**12, 10**12 + 100), 4)
        edges = [
            (source, rng.choice(pool), choice, rng.choice("PPPPUF"),
             rng.randrange(6), rng.randrange(-6, 7))
            for source in sources
            for choice in (0, 1)
        ]
        sources = sorted({edge[1] for edge in edges})
        rng.shuffle(edges)
        layers.append(tuple(edges))
    return tuple(layers)


class HeldFrontier(unittest.TestCase):
    def test_empty_and_ineligible(self):
        for constant in "PUF":
            for budget in (0, 10**60):
                expected = ((0, 0, 0),) if constant == "P" else ()
                self.assertEqual(frontier((constant, ()), budget), expected)
        self.assertEqual(frontier(("P", (((0, 0, 0, "U", 0, 50),
                                          (0, 0, 1, "F", 0, 100)),)), 0), ())

    def test_equal_allocations_and_later_reconvergence(self):
        graph = ("P", (
            ((0, 851, 1, "P", 2, 4), (0, 913, 0, "P", 0, 0)),
            ((851, 73, 0, "P", 0, 0), (913, 91, 1, "P", 2, 4),
             (913, 73, 0, "P", 0, 0), (851, 91, 1, "P", 2, 4)),
            ((91, 0, 0, "P", 0, 0), (73, 0, 1, "P", 0, 1),
             (91, 0, 1, "P", 0, 1), (73, 0, 0, "P", 0, 0)),
        ))
        self.assertEqual(frontier(graph, 4), ((0, 1, 4), (2, 5, 5), (4, 9, 7)))

    def test_same_choice_can_be_an_identical_edge(self):
        graph = ("P", (
            ((0, 123456, 1, "P", 0, -3), (0, 123456, 0, "P", 0, -3)),
            ((123456, 0, 1, "P", 0, 1), (123456, 0, 0, "P", 0, 0)),
        ))
        self.assertEqual(frontier(graph, 0), ((0, -2, 2),))

    def test_exhaustive_small_paths(self):
        rng = random.Random(202787)
        for n in range(7):
            for trial in range(25):
                layers = random_graph(rng, n)
                constant = "PUF"[trial % 3] if trial < 3 else "P"
                graph = constant, layers
                for budget in (0, 2, 5, 9, 15, 100):
                    with self.subTest(n=n, trial=trial, budget=budget):
                        self.assertEqual(frontier(graph, budget), enumerate_paths(graph, budget))

    def test_long_sparse_graph_and_huge_numbers(self):
        n = 2000
        charge = 10**70 + 9
        gain = 10**90
        layers = []
        for bit in range(n):
            source = 0 if bit == 0 else 10**40 + bit - 1
            target = 0 if bit == n - 1 else 10**40 + bit
            reward = gain if bit in (1397, 1999) else gain - 1
            layers.append(((source, target, 1, "P", charge, reward),
                           (source, target, 0, "P", 0, 0)))
        self.assertEqual(frontier(("P", tuple(layers)), 2 * charge - 1),
                         ((0, 0, 0), (charge, gain, 1 << 1397)))
