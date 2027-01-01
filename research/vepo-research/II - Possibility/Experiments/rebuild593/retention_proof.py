"""Verify a product of local witness diagrams against conditional hitting bounds."""

from collections import defaultdict
from itertools import product

from affine_sweep import bits
from attached_inverse import satisfies
from attached_rules import TRUE
from donor_response import labels
from migration_check import require
from overlap_cover import hit
from preference_cores import simplify_units, soft


def objective(chunks, votes):
    prefs, weights = [], []
    baseline = 0
    for _, _, r, g, n, count in chunks:
        require(n > 0 and 0 <= count <= votes)
        baseline += n * min(count, votes - count)
        if 2 * count != votes:
            prefs.append(soft(r, g, 2 * count > votes))
            weights.append(n * abs(2 * count - votes))
    return baseline, prefs, weights


def cost(chunks, votes, x):
    return sum(n * (votes - count if flag else count)
               for (*_, n, count), flag in zip(chunks, labels(chunks, x), strict=True))


def conflict_groups(cores, clauses, prefs, demands, scopes, work, components=None):
    """Verify refutations and put all conflicts sharing any penalty in one bucket."""
    groups = []
    for requests, payers in cores:
        need = frozenset(requests)
        ids = set(payers)
        require(need <= demands.keys() and ids and len(payers) == len(ids))
        require(all(type(i) is int and 0 <= i < len(prefs) for i in ids))
        rows = clauses + [c for j in requests for c in demands[j]]
        rows.extend(c for i in payers for c in prefs[i])
        if simplify_units(rows, work) is not None:
            # Every assignment takes one of these branches.
            require(all(simplify_units(rows + [(v,)], work) is None for v in (1627, -1627)))
            work["splits"] += 1
        kept = []
        component = [(need, tuple(payers))]
        for previous, items in groups:
            if ids.isdisjoint(previous):
                kept.append((previous, items))
            else:
                ids.update(previous)
                component.extend(items)
        groups = kept + [(ids, component)]
    if components is not None:
        components.extend(groups)
    buckets = defaultdict(list)
    for _, items in groups:
        conditions = frozenset().union(*(need for need, _ in items))
        matches = [k for k, scope in enumerate(scopes) if conditions <= scope]
        require(not conditions or len(matches) == 1)
        buckets[matches[0] if conditions else None].extend(items)
    return buckets


def bound(items, selected, weights, work):
    return hit([ids for need, ids in items if need <= selected], weights, work)[0]


def patches(block, variables, known):
    require(1 <= len(block) <= 64)
    nodes = [None]
    for j, lo, hi, indices in block:
        require(type(j) is int and j in known)
        require(all(type(i) is int and 0 <= i < len(nodes) for i in (lo, hi)))
        require(len(indices) == len(set(indices)) and set(indices) <= variables)
        nodes.append((j, lo, hi, sum(1 << i for i in indices)))
    return nodes


def walk(nodes, selected):
    k = len(nodes) - 1
    while k:
        j, lo, hi, mask = nodes[k][:4]
        if j in selected:
            yield k, j, mask
            k = hi
        else:
            k = lo


def local_rows(nodes, scope, costs, work):
    """Recover each high edge's cost from prefixes with the remaining inputs zero."""
    amounts = {}
    changes = {}
    for take in product((False, True), repeat=len(scope)):
        active = frozenset(j for j, flag in zip(sorted(scope), take) if flag)
        changes[active] = costs(active)
    require(changes[frozenset()] == 0)
    for active, change in changes.items():
        work.charge("local", 1, 400000)
        seen = frozenset()
        total = mask = 0
        for k, j, flips in walk(nodes, active):
            following = seen | {j}
            delta = changes[following] - changes[seen]
            require(amounts.setdefault(k, delta) == delta)
            total += delta
            mask ^= flips
            seen = following
        require(total == change)
        yield active, change, mask
    require(len(amounts) == len(nodes)-1)
    for k, delta in amounts.items():
        nodes[k] = (*nodes[k], delta)



def assignment(reference, mask):
    return {i: value ^ bool(mask >> i & 1) for i, value in reference.items()}


def check_product(reference, choices, clauses, demands, scopes, chunks, votes):
    """Require a uniform satisfying block for each clause, and separable costs."""
    owners = {}
    for k, masks in enumerate(choices):
        for mask in masks:
            for i in bits(mask):
                require(owners.setdefault(i, k) == k)
    fixed = {i if b else -i for i, b in reference.items() if i not in owners} | {TRUE}
    for j, units in demands.items():
        for literal, in units:
            if literal not in fixed:
                require(abs(literal) in owners and j in scopes[owners[abs(literal)]])
    for row in clauses:
        if not fixed.isdisjoint(row):
            continue
        # One block must guarantee the clause for all of its own choices.
        local = defaultdict(list)
        for t in row:
            if abs(t) in owners:
                local[owners[abs(t)]].append(t)

        def guaranteed(k):
            return all(any((reference[abs(t)] ^ bool(mask >> abs(t) & 1)) == (t > 0)
                           for t in local[k]) for mask in choices[k])

        require(any(guaranteed(k) for k in local))
    for _, _, r, g, _, count in chunks:
        if 2 * count != votes and -r not in fixed and -g not in fixed:
            require(len({owners[abs(t)] for t in (r, g) if t not in fixed}) <= 1)
    return len(owners)


class Certificate:
    """Validate the entire family before exposing any query."""

    def __init__(self, doc, variables, clauses, chunks, votes, work):
        self.requests = frozenset(doc["requests"])
        require(len(self.requests) == len(doc["requests"]))
        require(all(type(j) is int and 0 <= j < len(chunks) for j in self.requests))
        demands = {j: soft(*chunks[j][2:4], True) for j in self.requests}
        bits_on = int(doc["reference"], 16)
        require(bits_on >= 0 and set(bits(bits_on)) <= variables)
        x = {j: bool(bits_on >> j & 1) for j in variables}
        require(all(satisfies(c, x) for c in clauses))
        self.reference = x
        self.loss = cost(chunks, votes, x)
        self.blocks = [patches(b, variables, self.requests) for b in doc["blocks"]]
        scopes = [{row[0] for row in nodes[1:]} for nodes in self.blocks]
        require(sum(map(len, scopes)) == len(set().union(*scopes)))
        require(all(len(scope) <= 10 for scope in scopes))
        base, prefs, weights = objective(chunks, votes)
        self.components = []
        groups = conflict_groups(doc["conflicts"], clauses, prefs, demands, scopes, work,
                                 self.components)
        offsets = [bound(groups[k], set(), weights, work) for k in range(len(scopes))]
        require(base + bound(groups[None], set(), weights, work) + sum(offsets) == self.loss)

        choices = []
        for k, nodes in enumerate(self.blocks):
            def increment(active):
                return bound(groups[k], active, weights, work) - offsets[k]

            masks = set()
            for active, change, mask in local_rows(nodes, scopes[k], increment, work):
                model = assignment(x, mask)
                present = labels(chunks, model)
                require(all(present[j] for j in active))
                work.charge("score_rows", len(chunks))
                require(cost(chunks, votes, model) == self.loss + change)
                masks.add(mask)
            choices.append(masks)
        self.width = check_product(x, choices, clauses, demands, scopes, chunks, votes)

    def query(self, requested):
        active = frozenset(requested)
        require(active <= self.requests)
        loss, mask = self.loss, 0
        for nodes in self.blocks:
            for k, _, flips in walk(nodes, active):
                mask ^= flips
                loss += nodes[k][4]
        return loss, mask

    def model(self, requested):
        loss, mask = self.query(requested)
        return loss, assignment(self.reference, mask)
