"""Recover implicit winners and autonomous teams without seeing the energy."""

from dataclasses import dataclass

from staircase import _equations, _key, _terms, evaluate


@dataclass(frozen=True)
class Hidden:
    sizes: tuple
    blocks: tuple
    rank: int
    columns: int
    calls: int
    bits: int
    equations: dict

    def accepts(self, x):
        """Exact under the promised degree bound and exact optimizer."""
        return (len(x) == len(self.sizes)
                and all(type(v) is int and 0 <= v < n for v, n in zip(x, self.sizes))
                and all(all(x[i] == a for i, a in m) == evaluate(rhs, x)
                        for m, rhs in self.equations.items()))


def learn(sizes, degree, choose):
    """choose(poly) maximizes the supplied polynomial among hidden winners."""
    sizes = tuple(sizes)
    if type(degree) is not int or degree < 1:
        raise ValueError("degree must be positive")
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid domains")
    terms = sorted(_terms(sizes, degree), key=_key)
    rules, rank, calls, bits = _equations(sizes, terms, choose)
    group = list(range(len(sizes)))
    for lhs, rhs in rules.items():
        merged = {group[i] for m in (lhs, *rhs) for i, a in m}
        if len(merged) > 1:
            first = min(merged)
            group = [first if g in merged else g for g in group]
    blocks = tuple(tuple(i for i, v in enumerate(group) if v == j)
                   for j in sorted(set(group)))
    return Hidden(sizes, blocks, rank, len(terms), calls, bits, rules)
