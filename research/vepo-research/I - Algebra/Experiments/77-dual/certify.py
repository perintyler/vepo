"""Certify read-once plans against arbitrary repeated decision programs."""

from collections import Counter, defaultdict
from dataclasses import dataclass

from binary_normal import normalize_binary
from once import _frame


@dataclass(frozen=True)
class Certificate:
    """A verified upper bound with an additive worst-case improvement limit."""

    plan: tuple
    cost: int
    lower: int

    @property
    def optimal(self):
        return self.cost == self.lower


def _overlap(a, b, weight, remaining, work):
    """Weighted LCS by increasing matched positions, with safe upper fallback."""
    if not a or not b:
        return 0
    positions = defaultdict(list)
    for j, t in enumerate(b, 1):
        positions[t].append(j)
    matches = sum(len(positions[t]) for t in a)
    if matches > remaining:
        work['fallbacks'] += 1
        return sum(weight[t] * n for t, n in (Counter(a) & Counter(b)).items())
    work['matches'] += matches
    tree = [0] * (len(b) + 1)
    best = 0
    for t in a:
        for j in reversed(positions[t]):
            i = j - 1
            top = 0
            while i:
                top = max(top, tree[i])
                i &= i - 1
            value = top + weight[t]
            best = max(best, value)
            while j < len(tree):
                tree[j] = max(tree[j], value)
                j += j & -j
    return best


def certify_once(stages, header=1, *, extra=0, token_cost=None, max_matches=100_000, work=None):
    """Optimize a read-once plan and bound the savings from arbitrary repeats.

    Stages are (word,) and (name, zero_word, one_word). Each name occurs
    at most once. Stored tokens cost one by default. Each menu costs header
    plus extra if named. The returned cost and lower bound are exact integers.
    """
    if (type(header) is not int or header < 1 or type(extra) is not int or extra < 0
            or type(max_matches) is not int or max_matches < 0):
        raise ValueError('expected positive header, nonnegative extra and limit')
    if work is None:
        work = Counter()
    plan = []
    seen = set()
    weight = {}
    for stage in stages:
        g = tuple(stage)
        if len(g) == 1:
            words = (tuple(g[0]),)
            plan.append(words)
        elif len(g) == 3:
            if g[0] in seen:
                raise ValueError('repeated name')
            seen.add(g[0])
            words = tuple(map(tuple, g[1:]))
            plan.append((words[0],) if words[0] == words[1] else (g[0], *words))
        else:
            raise ValueError('expected (word,) or (name, zero_word, one_word)')
        for word in words:
            for t in word:
                if t not in weight:
                    price = 1 if token_cost is None else token_cost(t)
                    if type(price) is not int or price < 1:
                        raise ValueError('expected positive integer token cost')
                    weight[t] = price
    target = _frame(plan, header, weight.__getitem__)
    cost = 0
    for g in target:
        named = len(g) == 3
        cost += header + extra * named
        cost += sum(weight[t] for word in (g[1:] if named else g) for t in word)

    saving = 0
    start = work['matches']
    normal = normalize_binary(g[1:] if len(g) == 3 else g for g in plan)
    for menu in normal:
        if len(menu) == 2:
            a, b = menu
            cap = max_matches - (work['matches'] - start)
            overlap = _overlap(a, b, weight, cap, work)
            saving += max(0, overlap - extra)
            work['overlap'] += overlap
            work['essential'] += 1
    return Certificate(target, cost, cost - saving)
