"""Local lower bounds and exact ordering inside submodular cost blocks."""

from collections import Counter
from fractions import Fraction

from migration_check import require
from products import bits


class Work(Counter):
    def charge(self, key, n, limit=40_000_000):
        self[key] += n
        if self[key] > limit:
            raise OverflowError("cumulative ordering limit on "+key)


class Costs:
    """The change in misses when moving from the start of an interval."""

    def __init__(self, old, new, work):
        self.old = old
        self.new = new
        self.work = work

    def cost(self, x):
        self.work.charge("scores", len(self.old)+len(self.new))
        return (sum(v for m, v in self.old.items() if m & x)
                - sum(v for m, v in self.new.items() if not m & ~x))

    def restrict(self, start, domain):
        require(not start & domain)
        self.work.charge("projection", len(self.old)+len(self.new))
        old, new = Counter(), Counter()
        for m, v in self.old.items():
            if not m & start and m & domain:
                old[m & domain] += v
        for m, v in self.new.items():
            if not m & ~(start | domain) and m & domain:
                new[m & domain] += v
        return Costs(old, new, self.work)


def local_table(width, terms, work):
    """Return the worst chord violation or the minimum area and its order."""
    size = 1 << width
    work.charge("states", size, 4_000_000)
    work.charge("updates", width*size*3//2)
    work["width"] = max(width, work["width"])
    old, new = [0]*size, [0]*size
    for side, m, v in terms:
        (old, new)[side][m] += v
    for j in bits(size-1):
        for i in range(size):
            if i & j:
                old[i] += old[i ^ j]
                new[i] += new[i ^ j]
    cost = [old[-1]-old[size-1-i]-new[i] for i in range(size)]
    change = cost[-1]
    worst = min(range(size), key=lambda i: width*cost[i]-change*i.bit_count())
    if worst:
        return worst, None, None, None
    for i in range(1, size):
        cost[i] += min(cost[i ^ j] for j in bits(i))
    i = size-1
    order = []
    while i:
        j = min(bits(i), key=lambda a: cost[i ^ a])
        order.append(j.bit_length()-1)
        i ^= j
    return 0, change, cost[-1], order[::-1]


class Tables:
    def __init__(self):
        self.cache = {}

    def lookup(self, costs, prefix, block):
        width = block.bit_count()
        if width > 17:
            raise OverflowError("ordering block too wide")
        digits = list(bits(block))
        enc = {j: 1 << i for i, j in enumerate(digits)}
        local = costs.restrict(prefix, block)
        terms = []
        for side, bag in enumerate((local.old, local.new)):
            for m, v in bag.items():
                terms.append((side, sum(enc[j] for j in bits(m)), v))
        key = width, tuple(sorted(terms))
        if key not in self.cache:
            costs.work.charge("key_terms", len(terms)+1, 1_000_000)
            self.cache[key] = local_table(*key, costs.work)
        worst, inc, area, order = self.cache[key]
        if worst:
            return sum(digits[j.bit_length()-1] for j in bits(worst)), None, None, None
        return 0, inc, area, [digits[j] for j in order]


def certify(tables, costs, domain, blocks, activation, terminal, threshold):
    """Prove minimum total on this domain and optionally a per-size lower bound."""
    prefix = gain = 0
    total = activation*domain.bit_count()-terminal
    prev = None
    order = []
    require(isinstance(blocks, list))
    costs.work.charge("blocks", len(blocks), 1_000_000)
    for block in blocks:
        require(type(block) is int and block > 0 and not block & (prefix | ~domain))
        violation, inc, area, digits = tables.lookup(costs, prefix, block)
        require(not violation)
        slope = Fraction(inc, len(digits))
        require(prev is None or prev <= slope)
        prev = slope
        order.extend(digits)
        prefix |= block
        total += area+len(digits)*gain
        gain += inc
        if threshold is not None:
            require(gain+activation >= threshold*prefix.bit_count())
    require(prefix == domain)
    if threshold is not None:
        require(gain+activation-terminal >= threshold*domain.bit_count())
    return total, order
