"""Prime teams for hidden pairwise costs from additive tie preferences."""

from dataclasses import dataclass
from itertools import combinations

from teams import _insert, _span


@dataclass(frozen=True)
class Partition:
    blocks: tuple
    rank: int
    basis_calls: int
    insertion_calls: int
    prefix_calls: int
    pair_calls: int
    bits: int

    @property
    def calls(self):
        return self.basis_calls+self.insertion_calls+self.prefix_calls+self.pair_calls


def discover(sizes, choose, *, batched=False):
    """Assume a nonempty winner relation for a hidden unary plus pair energy.

    choose(scores) returns a winner maximizing additive integer preferences
    on the winners. Hard constraints must admit finite pairwise penalties.
    """
    sizes = tuple(sizes)
    if any(type(n) is not int or n <= 0 for n in sizes):
        raise ValueError("bad domain")
    samples = []

    def query(scores):
        y = tuple(choose(scores))
        if len(y) != len(sizes) or any(type(a) is not int or not 0 <= a < n
                                       for a, n in zip(y, sizes)):
            raise ValueError("bad reply")
        return y

    def collect(scores):
        y = query(scores)
        samples.append(y)
        return y

    rows, calls, bits = _span(sizes, collect)
    origin = samples[0]
    labels = list(range(len(sizes)))

    def merge(ids):
        hit = {labels[i] for i in ids}
        if len(hit) > 1:
            first = min(hit)
            labels[:] = [first if a in hit else a for a in labels]

    def partition():
        return tuple(tuple(i for i, g in enumerate(labels) if g == j)
                     for j in sorted(set(labels)))

    active = set()
    for row in rows.values():
        group = {i for i, a in row}
        active.update(group)
        merge(group)

    def perturbations(block):
        basis = {}
        for sample in samples[1:]:
            delta = {}
            for i in block:
                if sample[i] != origin[i]:
                    delta[i, sample[i]] = 1
                    delta[i, origin[i]] = -1
            if delta and _insert(basis, delta):
                yield sample

    def extend(pins):
        scores = tuple(tuple(int(a == pins.get(i)) for a in range(n))
                       for i, n in enumerate(sizes))
        reply = query(scores)
        return all(reply[i] == a for i, a in pins.items())

    def insert(block, sample):
        return {i: sample[i] for i in block}

    base = dict(enumerate(origin))
    stable = {}
    singles = prefixes = pairs = 0
    while True:
        parts = [b for b in partition() if b[0] in active]
        block = next((b for b in parts if b not in stable), None)
        if block is None:
            break
        directions = list(perturbations(block))
        for sample in directions:
            pins = insert(block, sample)
            singles += 1
            if extend(base | pins):
                continue
            # Empty prefix extends by the sampled winner, full prefix fails.
            rest = [b for b in parts if b != block]
            lo, hi = 0, len(rest)
            if hi == 0:
                raise ValueError("inconsistent winner oracle")
            while hi-lo > 1:
                mid = (hi+lo)//2
                prefixes += 1
                if extend(pins | {i: origin[i] for b in rest[:mid] for i in b}):
                    lo = mid
                else:
                    hi = mid
            merge((block[0], rest[lo][0]))
            break
        else:
            stable[block] = directions

    if batched:
        from batched import resolve

        def compatible(directions):
            pins = base.copy()
            for i, k in directions:
                b = parts[i]
                pins.update(insert(b, stable[b][k]))
            return extend(pins)

        result = resolve([len(stable[b]) for b in parts], compatible)
        for connected in result.components:
            merge(parts[i][0] for i in connected)
        return Partition(partition(), len(rows), calls, singles, prefixes, result.calls, bits)

    # All directions below can be inserted alone. Test their mixed terms.
    for a, b in combinations(parts, 2):
        for x in stable[a]:
            for y in stable[b]:
                if labels[a[0]] == labels[b[0]]:
                    break
                pairs += 1
                if not extend(base | insert(a, x) | insert(b, y)):
                    merge((a[0], b[0]))
                    break
    return Partition(partition(), len(rows), calls, singles, prefixes, pairs, bits)
