"""Compositional minimax certificates for wide target tries."""
from dataclasses import dataclass

from guards import _valid


@dataclass(frozen=True)
class Node:
    path: bytes
    children: tuple
    worst: int
    empty: int
    rule: str
    tight: bool


def _node(path, children):
    if not children:
        return Node(path, (), 1, 1, 'terminal', True)
    row = tuple(sorted(children, key=lambda x: x.empty - x.worst))
    total = sum(x.worst for x in row)
    first = row[0]
    if first.empty < first.worst:
        e = first.empty + len(row)
        # One chain of three below this root and any number of terminal siblings.
        broom = (first.rule == 'unary' and first.children[0].rule == 'star'
                 and first.worst == 3 and all(x.worst == 1 for x in row[1:]))
        return Node(path, row, total, e, 'share', broom)
    if not all(x.tight for x in row):
        raise ValueError("unproved child tightness")
    if all(x.worst == 1 for x in row):
        return Node(path, row, total+1, total+1, 'star', True)
    if len(row) == 1:
        return Node(path, row, total+1, 2, 'unary', False)
    row = tuple(sorted(row, key=lambda x: -x.worst))
    return Node(path, row, total+1, 1, 'mixed', False)


def compile_forest(paths):
    """Return certified independent policies, or raise on an unproved shape."""
    root = {}
    for p in sorted(set(paths)):
        _valid(p)
        here = root
        for key in p.split(b'/'):
            if None in here:
                raise ValueError("comparable paths")
            here = here.setdefault(key, {})
        here[None] = True

    def build(prefix, trie):
        return tuple(_node(prefix + key, build(prefix + key + b'/', ch))
                     for key, ch in trie.items() if key is not None)

    return build(b'', root)


def verify(index, forest):
    """Return vacancy on a prebuilt Index, charging every probe."""
    positives = 0

    def count(x):
        nonlocal positives
        index.work['shape'] += 1
        m = index.counts[x.path]
        positives += int(m > 0)
        return m

    def visit(x):
        row = x.children
        if x.rule == 'terminal':
            return count(x) == 0
        if x.rule == 'star':
            return index.leaf(x.path) is None and all(visit(y) for y in row)
        if x.rule == 'unary':
            return visit(row[0]) if count(row[0]) else index.leaf(x.path) is None
        if x.rule == 'mixed':
            m = count(x)
            if not m:
                return True
            if m > 1:
                return all(visit(y) for y in row)
            for y in row:
                if count(y):
                    return visit(y) if y.children else False
            return index.leaf(x.path) is None
        start = positives
        if not visit(row[0]):
            return False
        for y in row[1:]:
            if positives != start:
                if not visit(y):
                    return False
            elif count(y) and (not y.children or not visit(y)):
                return False
        return positives != start or index.leaf(x.path) is None

    return all(visit(t) for t in forest)
