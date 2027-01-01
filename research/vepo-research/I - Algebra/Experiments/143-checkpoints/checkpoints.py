"""Certify every intermediate state under trusted per-edge write frames."""

from collections import Counter, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Packing:
    selected: tuple
    witnesses: tuple


def tree(parent, frames):
    """Entry i is a revision, parent -1 means the known initial state.

    Parents precede their children. A witness (i, key) represents the
    component rooted at i after cutting every write edge of that key.
    """
    if len(parent) != len(frames):
        raise ValueError("frame count")
    children = [[] for _ in range(len(parent)+1)]
    keys = [tuple(dict.fromkeys(row)) for row in frames]
    for i, p in enumerate(parent):
        if type(p) is not int or not -1 <= p < i:
            raise ValueError("parent order")
        children[p].append(i)
    selected, witnesses = [], []
    blocked = Counter()
    stack = [(i, None) for i in children[-1]]
    while stack:
        i, entry = stack.pop()
        if entry is None:
            stack.append((i, (len(selected), {k: blocked[k] for k in keys[i]})))
            stack.extend((c, None) for c in children[i])
            continue
        start, before = entry
        for k in keys[i]:
            if blocked[k]-before[k] == len(selected)-start:
                selected.append(i)
                witnesses.append((i, k))
                break
        for k in keys[i]:
            blocked[k] = before[k]+len(selected)-start
    return Packing(tuple(selected), tuple(witnesses))


@dataclass(frozen=True)
class Schedule:
    selected: tuple
    cost: int
    kernels: tuple


def line(frames, costs):
    """Minimum positive integer comparison cost on a linear history.

    kernels lists the irredundant inclusive intervals in increasing order.
    """
    n = len(costs)
    if len(frames) != n or any(type(c) is not int or c <= 0 for c in costs):
        raise ValueError("invalid prices")
    active = {}
    prior = []
    candidates = deque([(-1, 0)])
    left = -1
    kernels = []
    for i in range(n+1):
        old = left
        if i == n:
            left = max(left, max(active.values(), default=-1))
        else:
            for key in dict.fromkeys(frames[i]):
                left = max(left, active.get(key, -1))
                active[key] = i
        if left > old:
            kernels.append((left, i-1))
        while candidates[0][0] < left:
            candidates.popleft()
        prev, value = candidates[0]
        if i == n:
            break
        prior.append(prev)
        total = value+costs[i]
        while candidates and candidates[-1][1] >= total:
            candidates.pop()
        candidates.append((i, total))
    answer = []
    while prev >= 0:
        answer.append(prev)
        prev = prior[prev]
    return Schedule(tuple(reversed(answer)), value, tuple(kernels))
