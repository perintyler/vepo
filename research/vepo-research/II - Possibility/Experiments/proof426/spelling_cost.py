"""Compile a switchable dictionary to exact adaptive single-byte probe costs."""

from collections import Counter, defaultdict
from math import inf

from spelling_source import require


class Work(Counter):
    def charge(self, key, n, limit=40_000_000):
        self[key] += n
        if self[key] > limit:
            raise OverflowError(key)


def bits(x):
    while x:
        yield x & -x
        x &= x-1


def subsets(mask):
    x = mask
    while x:
        yield x
        x = (x-1) & mask
    yield 0


def convolve(a, b, work):
    work.charge("pairs", len(a)*len(b))
    c = [inf]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x+y < c[i+j]:
                c[i+j] = x+y
    return c


class Dictionary:
    """One length. Bits index the union of keys and sampled byte strings."""

    def __init__(self, length, old, new, profile, work):
        self.n = length
        self.work = work
        self.profile = profile
        self.words = sorted(old | new | set(profile))
        require(1 <= length <= 128 and len(self.words) <= 2048)
        require(all(len(s) == length for s in self.words))
        require(all(s.isascii() for s in old | new))
        require(all(type(w) is int and w > 0 for w in profile.values()))
        self.index = {s: 1 << i for i, s in enumerate(self.words)}
        self.fixed = self.encode(old & new)
        self.optional = self.encode(old ^ new)
        self.old = self.encode(old)
        self.new = self.encode(new)
        self.sample = self.encode(profile)
        self.mass = sum(profile.values())
        self.planes = [self.encode(s for s in profile if profile[s] >> j & 1)
                       for j in range(max(profile.values(), default=0).bit_length())]
        self.columns = []
        for i in range(length):
            parts = defaultdict(int)
            for s, bit in self.index.items():
                parts[s[i]] |= bit
            self.columns.append(dict(parts))
            work.charge("index", len(self.words))
        self.policy = {}
        self.roots = [self.compile_root(col) for col in self.columns]

    def encode(self, words):
        return sum(self.index[x] for x in words)

    def weight(self, mask):
        return sum((plane & mask).bit_count() << j for j, plane in enumerate(self.planes))

    def negative_cost(self, keys, rows):
        if not keys or not rows:
            return 0
        state = keys, rows
        if state in self.policy:
            return self.policy[state][0]
        self.work.charge("states", 1, 200_000)
        # Both masks are nonempty and disjoint. A splitting position exists.
        choices = []
        for i, col in enumerate(self.columns):
            self.work.charge("classes", len(col))
            children = [(keys & b, rows & b) for b in col.values() if keys & b and rows & b]
            if children == [state]:
                continue
            bound = self.weight(sum(y for _, y in children))
            choices.append((bound, i, children))
            if not children:
                break
        best = inf
        for bound, i, children in sorted(choices):
            if bound >= best:
                break
            total = sum(self.negative_cost(k, r) for k, r in children)
            if total < best:
                best, position = total, i
        require(best < inf)
        answer = self.weight(rows) + best
        self.policy[state] = answer, position
        return answer

    def compile_root(self, column):
        # A child has already tested the root position. Zero-weight keys
        # still participate in membership and in the exact change budget.
        terms = []
        for part in column.values():
            required = self.fixed & part
            switches = self.optional & part
            rows = self.sample & part
            if not rows or not (required | switches):
                continue
            self.work.charge("rows", 1 << switches.bit_count(), 2_000_000)
            values = {}
            for x in subsets(switches):
                keys = required | x
                values[x] = ((self.n-1)*self.weight(keys)
                             + self.negative_cost(keys, rows & ~keys))
            terms.append((switches, values))
        return terms

    def curve(self):
        """Minimum cost for each exact distance from old, with all roots free."""
        result = [inf]*(self.optional.bit_count()+1)
        for terms in self.roots:
            free = self.optional
            costs = [self.mass]
            for mask, values in terms:
                free ^= mask
                entries = [inf]*(mask.bit_count()+1)
                for x, value in values.items():
                    k = ((x ^ self.old) & mask).bit_count()
                    entries[k] = min(entries[k], value)
                costs = convolve(costs, entries, self.work)
            costs = convolve(costs, [0]*(free.bit_count()+1), self.work)
            result = [min(a, b) for a, b in zip(result, costs, strict=True)]
        if not self.fixed:
            result[self.old.bit_count()] = 0
        require(all(type(v) is int for v in result))
        return result

    def choose(self, keys):
        require(keys & self.fixed == self.fixed and not keys & ~(self.fixed | self.optional))
        if not keys:
            return 0, None
        return min((self.mass + sum(values[keys & mask] for mask, values in terms), i)
                   for i, terms in enumerate(self.roots))

    def lookup(self, keys, position, s):
        require(len(s) == self.n)
        rows = self.sample & ~keys
        used = 0
        while keys and used.bit_count() < self.n:
            if position is None:
                if rows:
                    position = self.policy[keys, rows][1]
                else:
                    position = next(i for i in range(self.n) if not (used >> i & 1))
            require(0 <= position < self.n and not used >> position & 1)
            used |= 1 << position
            branch = self.columns[position].get(s[position], 0)
            keys &= branch
            rows &= branch
            position = None
        return bool(keys), used.bit_count()

    def replay(self, keys):
        target, root = self.choose(keys)
        score = 0
        for s, weight in self.profile.items():
            found, n = self.lookup(keys, root, s)
            require(found == bool(self.index[s] & keys))
            score += n*weight
            self.work.charge("sample_probes", n)
        require(score == target)
        return target
