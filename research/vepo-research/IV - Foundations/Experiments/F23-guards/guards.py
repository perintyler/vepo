"""Latent line histories for investigation planning. Never authorizes a splice."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import comb


def checked(n, guards):
    result = set()
    for a, b in guards:
        if type(a) is not int or type(b) is not int or not 0 <= a < b < n:
            raise ValueError("guard must be two increasing source positions")
        result.add((a, b))
    return frozenset(result)


class Histories:
    """Count and unrank embeddings subject to a conjunction of adjacency guards."""

    def __init__(self, source, target, guards=()):
        self.source, self.target = tuple(source), tuple(target)
        n, m = len(self.source), len(self.target)
        required = set()
        diff = [0] * (n + 1)
        for a, b in checked(n, guards):
            required.update((a, b))
            diff[a + 1] += 1
            diff[b] -= 1
        self.table = [[1] + [0] * m]
        self.required = required
        forbidden = 0
        for i, token in enumerate(self.source):
            forbidden += diff[i]
            previous = self.table[-1]
            row = [0] * (m + 1) if i in required else previous.copy()
            if not forbidden:
                for j, value in enumerate(self.target):
                    if token == value:
                        row[j + 1] += previous[j]
            self.table.append(row)
        self.count = self.table[-1][-1]

    def unrank(self, rank):
        if type(rank) is not int or not 0 <= rank < self.count:
            raise ValueError("invalid embedding rank")
        j = len(self.target)
        chosen = []
        for i in reversed(range(len(self.source))):
            skipped = 0 if i in self.required else self.table[i][j]
            if rank >= skipped:
                rank -= skipped
                chosen.append(i)
                j -= 1
        return tuple(reversed(chosen))


def any_edge(source, target, guards):
    """Exact number of histories containing at least one supplied single edge."""
    source, target = tuple(source), tuple(target)
    incoming = defaultdict(list)
    for a, b in checked(len(source), guards):
        incoming[b].append(a)
    total = Histories(source, target).count
    if not target:
        return 0
    previous = [int(token == target[0]) for token in source]
    for wanted in target[1:]:
        current = []
        prefix = 0
        for i, token in enumerate(source):
            value = prefix - sum(previous[a] for a in incoming[i]) if wanted == token else 0
            current.append(value)
            prefix += previous[i]
        previous = current
    return total - sum(previous)


@dataclass(frozen=True)
class Selection:
    choices: tuple[int, ...]
    population: int
    support: tuple[int, ...]
    estimated_hits: Fraction


def draws_per_candidate(count, slots, inverse_error, confidence_bits):
    """Sufficient iid draws per nonempty candidate for the bound in GUARDS.md."""
    if any(type(x) is not int or x < 1 for x in
           (count, slots, inverse_error, confidence_bits)) or slots > count:
        raise ValueError("expected positive integers with slots <= count")
    families = sum(comb(count, i) for i in range(slots + 1))
    return 3 * inverse_error**2 * (1 + confidence_bits + families.bit_length())


def select(source, target, candidates, slots, draws, rng):
    """Greedy weighted coverage on conditional samples. Supply rng.randrange."""
    source, target = tuple(source), tuple(target)
    events = [checked(len(source), event) for event in candidates]
    if (type(slots) is not int or not 1 <= slots <= len(events)
            or type(draws) is not int or draws < 1):
        raise ValueError("invalid slots or draws")
    total = Histories(source, target).count
    if not total:
        raise ValueError("target inconsistent with deletion-only model")
    support = []
    weights = defaultdict(Fraction)
    for event in events:
        histories = Histories(source, target, event)
        support.append(histories.count)
        if not histories.count:
            continue
        for _ in range(draws):
            path = histories.unrank(rng.randrange(histories.count))
            edges = set(zip(path, path[1:]))
            hits = tuple(i for i, request in enumerate(events) if request <= edges)
            weights[hits] += Fraction(histories.count, draws * len(hits))
    chosen = []
    score = Fraction()
    for _ in range(slots):
        gains = [Fraction() for _ in events]
        for hits, weight in weights.items():
            for i in hits:
                gains[i] += weight
        best = max(range(len(events)), key=gains.__getitem__)
        if not gains[best]:
            break
        chosen.append(best)
        score += gains[best]
        weights = {hits: w for hits, w in weights.items() if best not in hits}
    return Selection(tuple(chosen), total, tuple(support), score)
