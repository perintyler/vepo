"""Minimum successful validation probes for exact antichain guards."""

from dataclasses import dataclass

from guards import Leaf, prefixes


def _trie(keys):
    paths = set(keys)
    nodes = {b'': []}
    for p in paths:
        if not isinstance(p, bytes) or not all(p.split(b'/')):
            raise ValueError("invalid path")
        nodes[p] = []
        for q in prefixes(p):
            if q in paths:
                raise ValueError("expected an antichain")
            nodes.setdefault(q, [])
    for p in sorted(nodes):
        if p:
            nodes[p.rpartition(b'/')[0]].append(p)
    return nodes


def _guards(inputs, empty):
    if inputs.keys() & empty or any(not isinstance(v, Leaf) for v in inputs.values()):
        raise ValueError("expected disjoint exact guards")
    _trie(inputs.keys() | empty)


@dataclass(frozen=True)
class Probes:
    counts: tuple
    absent: tuple

    def size(self, inputs):
        return len(inputs) + len(self.counts) + len(self.absent)

    def proves(self, inputs, empty, leaf, count):
        """True certifies the guards. False means inconclusive. Use one snapshot.

        leaf(p) returns a typed leaf or None. count(p) counts leaves at
        or below p. The count at b'' is the entire snapshot size.
        """
        empty = set(empty)
        _guards(inputs, empty)
        if any(leaf(p) != v for p, v in inputs.items()):
            return False
        if any(leaf(p) is not None for p in self.absent):
            return False
        answers = {p: count(p) for p in self.counts}
        owners = answers.keys()
        supported = {a for p in inputs for a in prefixes(p)}
        balance = answers.copy()

        def owner(p):
            q = b'' if b'' in owners else None
            for a in prefixes(p):
                if a in owners:
                    q = a
            return q

        for p, k in answers.items():
            if p:
                q = owner(p)
                if q is not None:
                    balance[q] -= k
            if k:
                supported.update(prefixes(p))
        for p in inputs:
            q = p if p in owners else owner(p)
            if q is not None:
                balance[q] -= 1
        # A positive count hidden under a vacant target invalidates the proof.
        if any(k and any(a in empty for a in prefixes(p)) for p, k in answers.items()):
            return False
        absent = set(self.absent)
        for e in empty:
            q = b'' if b'' in owners else None
            for a in prefixes(e):
                if a in owners:
                    q = a
                if (balance.get(q) != 0 and a not in supported and
                        answers.get(a, 0) < 2 and a not in absent):
                    return False
            if balance.get(e if e in owners else q) != 0:
                return False
        return True


def _offer(table, key, cost, trace):
    if key not in table or table[key][0] > cost:
        table[key] = cost, trace


def minimum(inputs, empty, tree):
    """Plan offline for a successful tree. The certificate stores no values."""
    empty = set(empty)
    _guards(inputs, empty)
    if any(tree.get(p) != v for p, v in inputs.items()) or tree.keys() & empty:
        raise ValueError("expected a successful snapshot")
    nodes = _trie(tree.keys() | empty)
    sizes, needs, best = {}, {}, {}
    for p in sorted(nodes, reverse=True):
        kids = nodes[p]
        sizes[p] = int(p in tree) + sum(sizes[c] for c in kids)
        needs[p] = p in empty or any(needs[c] for c in kids)
        table = best[p] = {}
        for white in (True, False):
            if (white and p in tree and p not in inputs) or (not white and p in empty):
                continue
            states = {False: (0, ())}
            for c in kids:
                next_states = {}
                for seen, (cost, trace) in states.items():
                    for yes in (False, True):
                        if (white, yes) in best[c]:
                            more, child = best[c][white, yes]
                            _offer(next_states, seen or yes, cost+more, (trace, child))
                states = next_states
            for seen, (cost, trace) in states.items():
                for query in (False, True):
                    point = bool(p and needs[p] and not white and not seen
                                 and not (query and sizes[p] >= 2))
                    positive = seen or p in inputs or (query and sizes[p] > 0)
                    actions = (trace, (p, query, point))
                    for parent in (True, False):
                        if query or parent == white:
                            _offer(table, (parent, positive), cost+query+point, actions)
    _, witness = min((pair for (w, _), pair in best[b''].items() if not w),
                     key=lambda pair: pair[0])
    stack, counts, absent = [witness], [], []
    while stack:
        item = stack.pop()
        if len(item) == 3:
            p, query, point = item
            if query:
                counts.append(p)
            if point:
                absent.append(p)
        else:
            stack.extend(item)
    return Probes(tuple(counts), tuple(absent))
