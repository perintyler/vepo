"""Exact shortest tree migrations with forced root occupations."""

from dataclasses import dataclass

from guards import Guard, Leaf, Plan, compile_edits, delete, move, put


@dataclass(frozen=True)
class Migration:
    plan: Plan
    order: tuple
    atoms: tuple
    saved: int


def optimize(n, arcs):
    """Maximize multiarcs directed to earlier vertices by subset DP."""
    if type(n) is not int or n < 0:
        raise ValueError("vertex count")
    weights = [[0]*n for _ in range(n)]
    for u, v in arcs:
        if not 0 <= u < n or not 0 <= v < n or u == v:
            raise ValueError("expected loopless graph")
        weights[u][v] += 1
    dp = [(0, None)]
    for mask in range(1, 1 << n):
        group = [i for i in range(n) if mask >> i & 1]
        dp.append(max((dp[mask ^ (1 << i)][0] + sum(weights[i][j] for j in group), i)
                      for i in group))
    order = []
    mask = (1 << n)-1
    while mask:
        i = dp[mask][1]
        order.append(i)
        mask ^= 1 << i
    return dp[-1][0], tuple(reversed(order))


def synthesize(roots, carriers, transfers):
    """Distinct top-level roots, one local leaf per root, transfers (u,v,leaf).

    Source and target names are generated distinct children. All leaf
    values must be unique across tokens, including the local ones.
    """
    n = len(roots)
    transfers = list(transfers)
    if (len(carriers) != n or len(set(roots)) != n or
            any(not p or b'/' in p for p in roots)):
        raise ValueError("invalid roots")
    leaves = [*carriers, *(v for _, _, v in transfers)]
    if len(set(leaves)) != len(leaves) or not all(isinstance(v, Leaf) for v in leaves):
        raise ValueError("expected distinct typed leaves")
    saved, order = optimize(n, [(u, v) for u, v, value in transfers])
    old = {p+b'/in': x for p, x in zip(roots, carriers)}
    new = {p+b'/out': x for p, x in zip(roots, carriers)}
    positions = {u: i for i, u in enumerate(order)}
    leave, arrive = [[] for _ in roots], [[] for _ in roots]
    for i, (u, v, value) in enumerate(transfers):
        tag = str(i).encode()
        a, b = roots[u]+b'/from'+tag, roots[v]+b'/to'+tag
        old[a] = new[b] = value
        if positions[v] < positions[u]:
            leave[u].append(move(a, b, value))
        else:
            leave[u].append(delete(a, value))
            arrive[v].append(put(b, value, Guard.ABSENT))
    atoms = []
    for u in order:
        p = roots[u]
        atoms.extend(leave[u])
        atoms.append(move(p+b'/in', p, carriers[u]))
        atoms.append(move(p, p+b'/out', carriers[u]))
        atoms.extend(arrive[u])
    plan = Plan(tuple(sorted(roots)), tuple(sorted(old.items())), tuple(sorted(new.items())))
    if compile_edits(atoms) != plan or len(atoms) != 2*len(old)-saved:
        raise AssertionError("incorrect migration")
    return Migration(plan, order, tuple(atoms), saved)
