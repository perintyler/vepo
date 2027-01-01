"""Deduplicate translated price sets and recover an attaining edit rank."""

from collections import defaultdict

from migration_check import require
from order_blocks import Work
from product_proof import subsets


def subtract(a, b):
    return tuple(i-j for i, j in zip(a, b, strict=True))


def normalize(costs):
    require(costs)
    anchor = min(costs)
    return tuple(sorted(subtract(c, anchor) for c in costs)), anchor


def contains(table, price):
    files, size, flips = price
    return size >= 0 and bool(table.get((files, flips), 0) >> size & 1)


def extend(table, choices, work):
    """Append a disjoint path group. Bit b denotes attainable charged size b."""
    result = defaultdict(int)
    for (files, flips), bits in table.items():
        for (extra, size, count), _ in choices:
            key = files+extra, flips+count
            width = bits.bit_length()+size
            work.charge("shifts", 1)
            work.charge("words", (width+63)//64)
            work.charge("bits", max(0, width-result[key].bit_length()), 100000000)
            result[key] |= bits << size
    return dict(result)


def reverse(table, choices, target):
    for cost, index in choices:
        prior = subtract(target, cost)
        if contains(table, prior):
            return prior, index
    raise ValueError("no attaining prefix")


def select_bit(bits, index):
    require(type(index) is int and 0 <= index < bits.bit_count())
    lo, hi = 0, bits.bit_length()
    while lo+1 < hi:
        mid = (lo+hi)//2
        if (bits & ((1 << mid)-1)).bit_count() <= index:
            lo = mid
        else:
            hi = mid
    return lo


class PriceAtlas:
    """The local family is translated by disjoint single-occurrence corrections."""

    def __init__(self, items, families):
        self.work = work = Work()
        self.width = len(families)
        require(self.width > 0)
        paths = defaultdict(list)
        for bit, (path, _, size) in enumerate(items):
            require(type(size) is int and size > 0)
            paths[path].append((bit, size))
        self.tables = [{(0, 0): 1}]
        self.steps = []
        for parts in sorted(paths.values(), key=lambda g: (sum(n for j, n in g), g)):
            if len(parts) > 14:
                raise OverflowError("local file choices")
            work.charge("subsets", 1 << len(parts), 2000000)
            options = [((int(bool(s)), sum(n for j, n in s), len(s)), sum(1 << j for j, n in s))
                       for s in subsets(parts)]
            self.steps.append(options)
            self.tables.append(extend(self.tables[-1], options, work))

        grouped = defaultdict(list)
        for code, family in enumerate(families):
            shape, anchor = normalize({c for c, d in family})
            grouped[shape].append((anchor, code))
        self.data = {}
        self.count = 0
        cache = {}
        for shape, anchors in sorted(grouped.items()):
            # Several shapes can share exactly the same translated anchor set.
            key = tuple(sorted({a for a, code in anchors}))
            if key not in cache:
                cache[key] = extend(self.tables[-1], [(a, None) for a in key], work)
            table = cache[key]
            n = sum(bits.bit_count() for bits in table.values())
            self.data[shape] = n, anchors, table
            self.count += n

    def rank(self, costs):
        shape, target = normalize(set(costs))
        require(shape in self.data)
        files, size, flips = target
        index = 0
        for group, (n, _, table) in self.data.items():
            if group == shape:
                require(contains(table, target))
                for pair, bits in sorted(table.items()):
                    if pair == (files, flips):
                        return index + (bits & ((1 << size)-1)).bit_count()
                    index += bits.bit_count()
            index += n
        raise ValueError("unknown price set")

    def select(self, rank):
        """Return a price set and one edit rank attaining it."""
        require(type(rank) is int and 0 <= rank < self.count)
        for shape, (n, anchors, table) in self.data.items():
            if rank >= n:
                rank -= n
                continue
            for (files, flips), bits in sorted(table.items()):
                length = bits.bit_count()
                if rank >= length:
                    rank -= length
                    continue
                origin = files, select_bit(bits, rank), flips
                costs = frozenset(tuple(a+b for a, b in zip(origin, delta)) for delta in shape)
                target, key = reverse(self.tables[-1], anchors, origin)
                for i in range(len(self.steps)-1, -1, -1):
                    target, mask = reverse(self.tables[i], self.steps[i], target)
                    key += self.width*mask
                require(target == (0, 0, 0))
                return costs, key
        raise ValueError("unknown price rank")
