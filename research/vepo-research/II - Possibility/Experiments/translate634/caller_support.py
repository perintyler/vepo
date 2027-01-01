"""Infer output dependencies, a read order and small visible supports."""

from collections import defaultdict
from functools import cache, reduce
from operator import or_

from migration_check import require
from products import bits


def union(values):
    return reduce(or_, values, 0)


def differences(relation, order, work):
    """Minimal input differences where equal current inputs give opposite outputs."""
    graph, root = relation

    def insert(family, mask):
        work.charge("insert", 1, 2000000)
        if mask in family:
            return
        work.charge("subset", len(family))
        if any(not old & ~mask for old in family):
            return
        family.difference_update([old for old in family if not mask & ~old])
        work.charge("allocated", 1, 1000000)
        family.add(mask)

    def pairs(p, q):
        i, left = graph[p]
        j, right = graph[q]
        require(i == j)
        for a, b, x in left:
            for c, d, y in right:
                yield min(x, y), max(x, y), i if a != c else 0, i if a == c and b != d else 0

    @cache
    def tails(p, q):
        if not p:
            require(not q)
            return {0}
        work.charge("pairs", 1, 200000)
        out = set()
        for x, y, diff, _ in pairs(p, q):
            for rest in tails(x, y):
                insert(out, diff | rest)
        return out

    out = {bit: set() for bit in order}
    prefix = {(root, root): {0}}
    try:
        for _ in order:
            pending = defaultdict(set)
            for (p, q), starts in prefix.items():
                for x, y, diff, opposite in pairs(p, q):
                    ends = tails(x, y)
                    for start in starts:
                        insert(pending[x, y], start | diff)
                        if opposite:
                            for end in ends:
                                insert(out[opposite], start | end)
            prefix = pending
        require(set(prefix) == {(0, 0)} and all(0 not in terms for terms in out.values()))
        work["obligations"] = sum(map(len, out.values()))
        return out
    finally:
        tails.cache_clear()


def blocked(links, unseen, work):
    """An observation is still needed if both inputs can agree on all seen bits."""
    work.charge("constraints", sum(len(links[i]) for i in bits(unseen)))
    return union(i for i in bits(unseen) if any(not t & ~unseen for t in links[i]))


def advice(links, work):
    """Any successful read order must pre-read a bit of each closed obstruction."""
    @cache
    def close(mask):
        work.charge("closures", 1, 200000)
        while mask:
            rest = blocked(links, mask, work)
            if rest == mask:
                break
            mask = rest
        return mask

    @cache
    def search(mask):
        if not mask:
            return 0
        work.charge("branches", 1, 200000)
        core = mask
        for bit in bits(mask):
            if core & bit:
                smaller = close(core ^ bit)
                if smaller:
                    core = smaller
        return min((b | search(close(mask ^ b)) for b in bits(core)), key=int.bit_count)

    try:
        return search(close(union(links)))
    finally:
        search.cache_clear()
        close.cache_clear()


def schedule(links, seed, work):
    """Read the seed first, reserving its outputs for the end."""
    require(not seed & ~union(links))
    unseen = union(links) ^ seed
    while unseen:
        rest = blocked(links, unseen, work)
        require(rest != unseen)
        yield from bits(unseen ^ rest)
        unseen = rest
    yield from bits(seed)


def supports(links, seed, order, work):
    """Smallest fixed extra inputs per output, with current input free."""
    @cache
    def hit(rows):
        if not rows:
            return 0
        work.charge("states", 1, 200000)
        work.charge("cells", len(rows), 2000000)
        row = min(rows, key=int.bit_count)
        require(row)
        work.charge("hits", row.bit_count()*len(rows))
        return min((b | hit(tuple(r for r in rows if not r & b)) for b in bits(row)),
                   key=int.bit_count)

    seen = seed
    selected = {}
    try:
        for bit in order:
            seen |= bit
            rows = tuple(sorted({mask & seen for mask in links[bit]}))
            selected[bit] = hit(rows)
        return selected
    finally:
        hit.cache_clear()
