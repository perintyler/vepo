"""Compile jointly optimal positive approval bits across two measured schedules."""
from functools import lru_cache
from itertools import product

from channels import Channels
from progress import _bits


def prefixes(seq):
    x = 0
    result = []
    for i in seq:
        x |= 1 << i
        result.append(x)
    return result


def choices(c, d, first, second, limit=200000):
    """Masks of two events that can turn on this monotone vote."""
    if not c or c & ~d:
        raise ValueError("bad vote")
    def window(path):
        for j, x in enumerate(path):
            if not c & ~x:
                yield j
            if not d & ~x:
                break
    a = tuple(window(first))
    b = tuple(window(second))
    if len(a)*len(b) > limit:
        raise OverflowError("candidate limit")
    pairs = []
    for i, j in product(a, b):
        if first[i] & ~(second[j-1] if j else 0) and second[j] & ~(first[i-1] if i else 0):
            pairs.append((1 << i) | (1 << (len(first)+j)))
    return tuple(pairs), len(a)*len(b)


def minimize(rows, limit=100000):
    """Least-cardinality event set containing one admissible pair per vote."""
    calls = 0

    @lru_cache(None)
    def solve(s):
        nonlocal calls
        calls += 1
        if calls > limit:
            raise OverflowError("search budget")
        best = None
        for row in rows:
            if any(not q & ~s for q in row):
                continue
            options = {q & ~s for q in row}
            singles = 0
            for u in options:
                if u.bit_count() == 1:
                    singles |= u
            opts = tuple(sorted(u for u in options if u.bit_count() == 1 or not u & singles))
            if not opts:
                raise ValueError("no legal pair")
            if best is None or len(opts) < len(best):
                best = opts
            if len(opts) == 1:
                break
        if best is None:
            return s
        return min((solve(s | q) for q in best), key=lambda z: (z.bit_count(), z))

    return solve(0), calls


class Joint:
    def __init__(self, down, teams, traces):
        first, second = traces
        self.base = Channels(down, teams, first)
        Channels(down, teams, second)
        self.rules = {}
        self.total = self.calls = self.pairs = 0
        for channel, tests in self.base.tests.items():
            a, b = channel
            paths = [prefixes([v for v in t if teams[v] == a]) for t in traces]
            rows = []
            for test in tests:
                opts, n = choices(test.direct, test.need, *paths, 200000-self.pairs)
                rows.append(opts)
                self.pairs += n
            selected, n = minimize(rows, 100000-self.calls)
            self.calls += n
            self.total += selected.bit_count()
            rules = []
            words = paths[0]+paths[1]
            for test, row in zip(tests, rows):
                pair = next(x for x in row if not x & ~selected)
                rules.append((test.job, (test.need, *(words[j] for j in _bits(pair)))))
            self.rules[channel] = rules

    def message(self, channel, own):
        """Veto mask. Older masks may delay approval but cannot falsely allow it."""
        return sum(1 << j for j, terms in self.rules[channel]
                   if not any(not t & ~own for t in terms))

    def replay(self, trace):
        labels = {ch: self.message(ch, 0) for ch in self.rules}
        cost = completed = 0
        for v in trace:
            completed |= 1 << v
            for ch in labels:
                if ch[0] == self.base.owners[v]:
                    nxt = self.message(ch, completed & self.base.masks[ch[0]])
                    cost += nxt != labels[ch]
                    labels[ch] = nxt
        return cost
