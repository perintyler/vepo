"""Verify a pinned storage frontier and allocate a worst-case probe budget."""

import json
from pathlib import Path

from spelling_cost import bits
from spelling_cover import difference, entry_count, witness
from spelling_roots import polynomial, retain
from spelling_source import require


LIMIT = 99


def lower_bound(tree, weights, target, clause, work, paid=0, denied=0):
    """Check a binary inclusion proof with clause prices at its leaves."""
    require(type(tree) is list)
    work.charge("proof_nodes", 1, 200_000)
    if tree and type(tree[0]) is int:
        i, left, right = tree
        require(0 <= i < len(weights))
        bit = 1 << i
        require(not (paid | denied) & bit)
        lower_bound(left, weights, target-weights[i], clause, work, paid | bit, denied)
        lower_bound(right, weights, target, clause, work, paid, denied | bit)
        return

    # A priced mask cannot already be covered. An empty residual clause
    # proves infeasibility, since all its positions have been denied.
    remaining = list(weights)
    for mask, price in tree:
        require(type(price) is int and price > 0)
        work.charge("prices", 1, 2_000_000)
        positions = clause(mask)
        require(not paid & positions)
        for bit in bits(positions & ~denied):
            remaining[bit.bit_length()-1] -= price
        target -= price
    require(min(remaining) >= 0 and target <= 0)


def verify_length(table, records, work, limit=LIMIT):
    """Check every interval and return (start, entry cost, positions)."""
    weights = [entry_count(table, i) for i in range(table.n)]
    require(min(weights) > 0)
    envelope = retain(table, work)
    costs = [polynomial(terms, work) for terms in table.roots]
    regrets = {}

    def clause(mask):
        require(type(mask) is int and mask & table.optional == mask)
        require(mask | table.fixed)
        if mask not in regrets:
            values = []
            for row in table.roots:
                work.charge("proof_terms", len(row))
                values.append(sum(tab[mask & part] for part, tab in row))
            opt = min(values)
            regrets[mask] = [v-opt for v in values]
        return sum(1 << i for i, loss in enumerate(regrets[mask]) if loss <= end)

    curve = []
    start = 0
    for end, selected, proof in records:
        require(type(end) is int and start <= end <= limit)
        require(type(selected) is int and 0 < selected < 1 << table.n)
        menu = [i for i in range(table.n) if selected >> i & 1]
        slots = sum(weights[i] for i in menu)
        # The menu must work at the tight end of the interval.
        for i in envelope:
            if i in menu:
                continue
            query = []
            for j in menu:
                q = difference(costs[j], costs[i])
                q[0] = q.get(0, 0) - start
                query.append(q)
            require(witness(query, table.optional, 0, work) is None)
        # Even at the loose end, no cheaper menu may exist.
        lower_bound(proof, weights, slots, clause, work)
        curve.append((start, slots, menu))
        start = end+1
    require(start == limit+1)
    return curve


def allocate(curves, budget, work):
    """Minimize entries. Break ties by position count then allocation."""
    require(type(budget) is int and 0 <= budget <= LIMIT)
    dp = [(0, 0, ())]*(budget+1)
    for curve in curves.values():
        work.charge("budget_pairs", len(curve)*(budget+1))
        dp = [min((dp[b-d][0]+cost, dp[b-d][1]+len(menu), dp[b-d][2]+(d,))
                  for d, cost, menu in curve if d <= b)
              for b in range(budget+1)]
    slots, _, used = dp[-1]
    allowances = dict(zip(curves, used, strict=True))
    menus = {n: next(m for d, _, m in curve if d == allowances[n])
             for n, curve in curves.items()}
    require(sum(used) <= budget)
    return slots, allowances, menus


def certified_menus(tables, budget, work):
    path = Path(__file__).with_name("spelling_frontier.json")
    records = json.loads(path.read_bytes())
    require(set(records) == set(map(str, tables)))
    curves = {n: verify_length(t, records[str(n)], work) for n, t in tables.items()}
    return allocate(curves, budget, work)
