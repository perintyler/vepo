"""Affine accounting of successful guarded index execution."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from typing import NamedTuple

from chain import writes
from guards import Leaf, prefixes


class Work(NamedTuple):
    roots: int = 0
    value: int = 0
    shape: int = 0
    write: int = 0
    count_update: int = 0


@dataclass(frozen=True)
class Account:
    n: int
    base: Work
    order: tuple
    splits: dict

    def price(self, x):
        if len(x) != self.n or any(type(t) is not int or t < 0 for t in x):
            raise ValueError("invalid phases")
        if any(x[i] > x[j] for i, j in self.order):
            return None
        out = list(self.base)
        for (i, j), charge in self.splits.items():
            if x[i] < x[j]:
                for k, cost in enumerate(charge):
                    out[k] += cost
        return Work(*out)


def account(jobs):
    """Exact transitions, each path at most once per job. None is absence."""
    jobs = [list(job) for job in jobs]
    net = writes(jobs)
    cols = defaultdict(Counter)
    counts = defaultdict(list)
    last = {}
    for i, job in enumerate(jobs):
        for p, old, new in job:
            if not isinstance(p, bytes) or not all(p.split(b'/')):
                raise ValueError("invalid path")
            if (old is new is None or
                    any(v is not None and not isinstance(v, Leaf) for v in (old, new))):
                raise ValueError("expected typed put or deletion")
            depth = p.count(b'/') + 1
            col = cols[(last[p], i) if p in last else None]
            col['roots'] += 1
            if old is None:
                col['shape'] += depth
            else:
                col['value'] += 1
            change = int(new is not None) - int(old is not None)
            if change:
                counts[p].append((i, change))
            last[p] = i
    if any(q in last for p in last for q in prefixes(p)):
        raise ValueError("comparable paths")
    cols[None]['write'] = net.final
    for i, j, w in net.splits:
        cols[i, j]['write'] = w
    for p, column in counts.items():
        depth = p.count(b'/') + 1
        cols[None]['count_update'] += depth*sum(a for i, a in column)**2
        for (i, a), (j, b) in combinations(column, 2):
            cols[i, j]['count_update'] -= 2*depth*a*b
    return Account(net.n, Work(**cols.pop(None)), net.order,
                   {key: Work(**v) for key, v in cols.items()})
