"""Minimize controlled endpoints and then added transitive comparabilities."""
from typing import NamedTuple

from consider import generators
from flexible import extend
from controlset import minimum, impose
from progress import _bits
from residuals import upsets


class Design(NamedTuple):
    support: int
    added: int
    edges: tuple
    order: tuple


def make(base, order, edges):
    edges = tuple(edges)
    return Design(len({i for pair in edges for i in pair}),
                  sum((x ^ y).bit_count() for x, y in zip(order, base)),
                  tuple(sorted(set(edges))), order)


def design(base, targets, limit=100000):
    """targets are all canonical accepted orders refining base."""
    up = upsets(base)
    problems = []
    for target in targets:
        q = tuple(target)
        edges = [(i, j) for i, j in generators(q) if not base[j] >> i & 1]
        problems.append(make(base, q, edges))
    best = min(problems)
    seed = minimum(base, [p.order for p in problems], min(limit, 1000))
    nodes = seed.calls
    best = min(best, make(base, impose(base, seed.word), zip(seed.word, seed.word[1:])))

    def charge():
        nonlocal nodes
        if nodes >= limit:
            raise OverflowError("role partition budget")
        nodes += 1

    def optimize(problem):
        q = problem.order
        if seed.exact and problem.added >= best.added:
            return
        future = upsets(q)

        def fits(i, j):
            if not seed.exact:
                return True
            extra = sum((q[i] & ~q[v]).bit_count() for v in _bits(future[j]))
            return problem.added + extra < best.added

        domains = []
        for x, y in problem.edges:
            left = sum(1 << a for a in _bits(up[x] & ~future[y]) if fits(a, y))
            right = sum(1 << b for b in _bits(base[y] & ~q[x]) if fits(x, b))
            if not left or not right:
                return
            domains.extend([left, right])
        indices = sorted(range(len(domains)),
                         key=lambda i: (sum(bool(m & domains[i]) for m in domains),
                                        domains[i].bit_count()))
        groups = []
        assigned = [None]*len(domains)

        def choose(i, order, edges):
            nonlocal best
            charge()
            if seed.exact and sum((a ^ b).bit_count() for a, b in zip(order, base)) >= best.added:
                return
            if i == len(groups):
                best = min(best, make(base, order, edges))
                return
            mask, side, members = groups[i]
            for a in _bits(mask):
                if side == 1 and base[a] & mask != 1 << a:
                    continue
                if side == 2 and up[a] & mask != 1 << a:
                    continue
                new = order
                extra = []
                for j in members:
                    assigned[j] = a
                    b = assigned[j ^ 1]
                    if b is None:
                        continue
                    u, v = (b, a) if j & 1 else (a, b)
                    if new[u] >> v & 1:
                        break
                    extra.append((u, v))
                    if not new[v] >> u & 1:
                        new = extend(new, u, v)
                else:
                    choose(i+1, new, edges+extra)
                for j in members:
                    assigned[j] = None

        def split(pos):
            charge()
            available = 0
            for mask, side, members in groups:
                available |= mask
            bound = len(groups)
            for j in indices[pos:]:
                if not domains[j] & available:
                    bound += 1
                    available |= domains[j]
            if bound > best.support:
                return
            if pos == len(indices):
                choose(0, q, [])
                return
            j = indices[pos]
            side = 1 << (j & 1)
            for i, old in enumerate(groups):
                common = old[0] & domains[j]
                if common:
                    groups[i] = common, side | old[1], old[2]+(j,)
                    split(pos+1)
                    groups[i] = old
            if len(groups) < best.support:
                groups.append((domains[j], side, (j,)))
                split(pos+1)
                groups.pop()

        split(0)

    try:
        for problem in sorted(problems):
            optimize(problem)
    except OverflowError:
        return best, nodes, False
    return best, nodes, True
