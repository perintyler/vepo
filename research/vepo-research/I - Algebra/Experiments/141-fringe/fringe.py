"""Plan exact guard certificates from bounded child-list advice."""

from collections import Counter
from guards import Leaf, prefixes
from shape import _trie, minimum


def bounded(inputs, empty, children, stats):
    """Use occupied child paths in arbitrary order. Verify with Probes.proves.

    With accurate advice on a successful tree, cost is minimum. A stale
    directory listing is just advice. Never trust it to certify success.
    """
    empty = set(empty)
    guard = _trie(inputs.keys() | empty)
    stats['guard'] += len(guard)
    proxy = dict(inputs)
    if empty:
        for p, kids in guard.items():
            if not kids:
                continue
            active = set(kids)
            cap = len(kids)+2
            stats['lists'] += 1
            for q in children(p):
                stats['visits'] += 1
                if q in active:
                    continue
                proxy[q] = Leaf(0o100644, b'proxy')
                stats['side'] += 1
                cap -= 1
                if not cap:
                    break
    return minimum(inputs, empty, proxy)


class Children:
    """One doubly linked list per occupied directory including virtual root."""

    def __init__(self):
        self.head = {}
        self.links = {}
        self.work = Counter()

    def __call__(self, p):
        q = self.head.get(p)
        while q is not None:
            yield q
            q = self.links[q][1]

    def update(self, q, present):
        p = q.rpartition(b'/')[0]
        if present:
            if q in self.links:
                raise ValueError("already present")
            right = self.head.get(p)
            if right is not None:
                self.links[right][0] = q
            self.links[q] = [None, right]
            self.head[p] = q
            self.work['insert'] += 1
        else:
            left, right = self.links.pop(q)
            if left is None:
                if right is None:
                    del self.head[p]
                else:
                    self.head[p] = right
            else:
                self.links[left][1] = right
            if right is not None:
                self.links[right][0] = left
            self.work['remove'] += 1

    def after_change(self, path, delta, counts):
        """Call after each leaf presence change using updated inclusive counts."""
        if delta not in (-1, 1):
            raise ValueError("expected unit presence change")
        for q in (*prefixes(path), path):
            self.work['examined'] += 1
            if counts[q] == int(delta == 1):
                self.update(q, delta == 1)
