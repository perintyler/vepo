"""Factor minimizers of higher-order costs by restricted evaluation equations."""

from dataclasses import dataclass
from itertools import combinations, product

from teams import _add, _insert, _separator


def _key(m):
    return len(m), m


def _terms(sizes, degree):
    for k in range(min(len(sizes), degree)+1):
        for group in combinations(range(len(sizes)), k):
            for a in product(*(range(1, sizes[i]) for i in group)):
                yield tuple(zip(group, a))


def evaluate(poly, x):
    return sum(c for m, c in poly.items() if all(x[i] == a for i, a in m))


def polynomial(sizes, factors):
    """Expand additive tables (sorted job tuple, function of a label tuple)."""
    out = {}
    for group, function in factors:
        if (tuple(sorted(set(group))) != group
                or any(not 0 <= i < len(sizes) for i in group)):
            raise ValueError("invalid job subset")
        table = {}
        for x in product(*(range(sizes[i]) for i in group)):
            table[x] = function(x)
        for k in range(len(group)):
            for x in table:
                if x[k]:
                    table[x] -= table[x[:k]+(0,)+x[k+1:]]
        for x, v in table.items():
            m = tuple((i, a) for i, a in zip(group, x) if a)
            _add(out, {m: v}, 1)
    return out


def _equations(sizes, mons, choose):
    rows = {}
    calls = bits = 0
    while len(rows) < len(mons):
        normal = _separator(rows, range(len(mons)))
        bits = max(bits, max(abs(v).bit_length() for v in normal.values()))
        for sign in (1, -1):
            calls += 1
            x = tuple(choose({mons[i]: sign*v for i, v in normal.items()}))
            if len(x) != len(sizes) or any(type(a) is not int or not 0 <= a < n
                                           for a, n in zip(x, sizes)):
                raise ValueError("invalid winner")
            v = {k: 1 for k, m in enumerate(mons) if all(x[i] == a for i, a in m)}
            if _insert(rows, v):
                break
        else:
            break
    standard = {mons[i] for i in rows}
    rules = {}
    for j, m in enumerate(mons):
        if j not in rows and all(m[:k]+m[k+1:] in standard for k in range(len(m))):
            rules[m] = {mons[i]: row[j] for i, row in rows.items() if j in row}
    return rules, len(rows), calls, bits


def _reduce(energy, rules):
    out = {}
    pending = dict(energy)
    while pending:
        m = max(pending, key=_key)
        value = pending.pop(m)
        ids = set(m)
        head = next((a for a in rules if ids.issuperset(a)), None)
        if head is None:
            out[m] = value
            continue
        rest = ids.difference(head)
        for b, v in rules[head].items():
            t = tuple(sorted(rest.union(b)))
            if len(dict(t)) == len(t):
                assert _key(t) < _key(m)
                _add(pending, {t: v}, value)
    return out


@dataclass(frozen=True)
class Result:
    blocks: tuple
    rank: int
    columns: int
    calls: int
    bits: int
    rules: dict
    reduced: dict


def staircase(sizes, energy, choose):
    """Use nonzero-label indicator monomials, with phase 0 as baseline.

    choose(poly) maximizes poly on the minimizers of energy. It must be
    exact. Include all hard constraints in energy via finite penalties.
    """
    sizes = tuple(sizes)
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid domains")
    for m, v in energy.items():
        if (type(v) is not int or tuple(sorted(m)) != m or len(dict(m)) != len(m)
                or any(type(i) is not int or type(a) is not int or not 0 <= i < len(sizes)
                       or not 1 <= a < sizes[i] for i, a in m)):
            raise ValueError("invalid monomial")
    poly = {m: c for m, c in energy.items() if c}
    d = max(2, max(map(len, poly), default=0))
    mons = sorted(_terms(sizes, d-1), key=_key)
    rules, rank, calls, bits = _equations(sizes, mons, choose)
    reduced = _reduce(poly, rules)
    labels = list(range(len(sizes)))

    def connect(terms):
        merged = {labels[i] for m in terms for i, a in m}
        if len(merged) > 1:
            first = min(merged)
            labels[:] = [first if v in merged else v for v in labels]

    for m, rhs in rules.items():
        connect((m, *rhs))
    for m in reduced:
        connect([m])
    blocks = tuple(tuple(i for i, t in enumerate(labels) if t == j) for j in sorted(set(labels)))
    return Result(blocks, rank, len(mons), calls, bits, rules, reduced)
