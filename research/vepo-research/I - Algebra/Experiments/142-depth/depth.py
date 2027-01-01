"""Exact no-advice path validation and a minimax sandwich for forests."""

from dataclasses import dataclass

from guards import prefixes
from shape import _guards, _trie


def price(d):
    if d < 1:
        raise ValueError("empty chain")
    return 1 + (d-1).bit_length()


def search(path, vacant, leaf, count):
    """Ordered ancestor chain. Require empty endpoint subtree if vacant,
    otherwise require point absence there too. All earlier nodes need
    point absence. Requires a valid snapshot.
    """
    if not path:
        raise ValueError("empty chain")
    if len(path) == 1 and vacant:
        return count(path[0]) == 0
    # Locate deepest occupied position, folding no occupation into first.
    lo, hi = 0, len(path)-1
    while lo < hi:
        mid = (lo+hi+1)//2
        if count(path[mid]):
            lo = mid
        else:
            hi = mid-1
    if vacant and lo == len(path)-1:
        return False
    return leaf(path[lo]) is None


@dataclass(frozen=True)
class Forest:
    inputs: dict
    segments: tuple
    parent: tuple
    terminal: tuple
    lower: int
    upper: int
    shared: int

    def accepts(self, leaf, count):
        """Both accessors must refer to the same prefix-free snapshot."""
        if any(leaf(p) != v for p, v in self.inputs.items()):
            return False
        positive = []
        frontier = set()
        for i, path in enumerate(self.segments):
            j = self.parent[i]
            if j is not None and not positive[j]:
                positive.append(False)
                continue
            if j is None and self.terminal[i]:
                if not search(path, True, leaf, count):
                    return False
                positive.append(False)
                continue
            yes = bool(count(path[0]))
            positive.append(yes)
            if yes:
                if self.terminal[i] and len(path) == 1:
                    return False
                frontier.discard(j)
                frontier.add(i)
        return all(search(self.segments[i], self.terminal[i], leaf, count)
                   for i in sorted(frontier))


def compile_forest(inputs, empty):
    empty = set(empty)
    _guards(inputs, empty)
    safe = {a for p in inputs for a in prefixes(p)}
    safe.add(b'')
    nodes = _trie(empty)
    chains = []
    parent = []
    terminal = []
    ids = {}
    children = []
    for p in sorted(nodes):
        if p in safe:
            continue
        a = p.rpartition(b'/')[0]
        j = ids.get(a)
        if j is None or len(nodes[a]) > 1:
            k = len(chains)
            if j is not None:
                children[j].append(k)
            parent.append(j)
            chains.append([])
            children.append([])
            terminal.append(False)
        else:
            k = j
        chains[k].append(p)
        ids[p] = k
        terminal[k] = p in empty
    lower = len(inputs)
    extra = 0
    weights = [price(len(c)) for c in chains]
    for i in reversed(range(len(chains))):
        weights[i] = max(weights[i], sum(weights[k] for k in children[i]))
        if parent[i] is None:
            lower += weights[i]
        extra += int(parent[i] is not None or not terminal[i])
    shared = len(inputs)+len(ids)
    return Forest(dict(inputs), tuple(map(tuple, chains)), tuple(parent),
                  tuple(terminal), lower, lower+extra, shared)


def partition(plan):
    """Assign each whole segment to the first terminal under it."""
    chains = {}
    first = {}
    for i in reversed(range(len(plan.parent))):
        j = first.get(i, i)
        chains.setdefault(j, []).append(i)
        if plan.parent[i] is not None:
            first[plan.parent[i]] = j
    return tuple(tuple(p for i in reversed(parts) for p in plan.segments[i])
                 for parts in chains.values())
