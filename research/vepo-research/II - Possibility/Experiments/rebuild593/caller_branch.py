"""Compile conditional cost laws and a program selector for the pinned instance."""

from collections import Counter, defaultdict
from functools import cache

from attached_inverse import satisfies
from attached_rules import TRUE
from caller_propagation import BASE, PAY, compatible, coverage, obstructions, propagate
from migration_check import require
from order_blocks import Work
from overlap_cover import hit
from retention_proof import assignment, cost, objective
from source_ordinal import digest


REACH = -2209
EXPECTED = {
    False: "b89679acdcee84c44d8fc1d4df130017f03b627881a601a960a794c07bb6cf89",
    True: "46664065ead5625313dccc5272a77446a846a29db950d6bf7185ebf3667cddc8",
}


def subset(inputs, s):
    return frozenset(j for i, j in enumerate(inputs) if s >> i & 1)


def wires(table, selected):
    loss = flips = 0
    for inputs, entries in table:
        address = sum(1 << i for i, j in enumerate(inputs) if j in selected)
        delta, mask = entries[address]
        loss += delta
        flips ^= mask
    return loss, flips


def extended(model, prefs):
    x = model | {TRUE: True}
    return x | {PAY + j: not all(satisfies(c, x) for c in group)
                for j, group in enumerate(prefs)}


def primary(index):
    """Tabulate each seed diagram separately, including the anchor entry."""
    tables = []
    for nodes in index.blocks:
        inputs = sorted({node[0] for node in nodes[1:]})
        entries = []
        for s in range(1 << len(inputs)):
            value, mask = index.query(subset(inputs, s))
            entries.append((value - index.loss, mask))
        tables.append((inputs, entries))
    return tables


def reachable(branch, more):
    """Build the larger first block and justify its lower bound in every case."""
    seed = branch.seed.index
    old, old_table = branch.tables[0]
    inputs = old + sorted(more)
    require(len(old) == 8 and len(inputs) == 14)
    cases = [subset(inputs, s) for s in range(1 << len(inputs))]
    work = branch.work
    masks = propagate(branch.chunks, cases, branch.rows, work)
    forced = {i - PAY for i in masks if PAY <= i < BASE}
    for ids, items in seed.components:
        # New payments cannot change the lower bound of another input block.
        if any(need.difference(inputs) for need, _ in items):
            require(ids.isdisjoint(forced))
    branch.reserved.update(forced)

    @cache
    def minimum(rows):
        return hit(rows, branch.weights, work)[0]

    # Witness hint learned from the two source revisions. The checks below
    # certify optimality regardless of how this set was discovered.
    correction = sum(1 << j for j in (1864, 1865, 1866, 1867, 1868, 1869, 1870, 1876, 1877))
    answers = []
    anchor = seed.reference
    for s, selected in enumerate(cases):
        _, patch = old_table[s & (len(old_table)-1)]
        if patch >> abs(REACH) & 1:
            patch ^= correction
        paid = set()
        work.charge("extract", len(masks))
        for t, triggers in masks.items():
            if triggers >> s & 1:
                if PAY <= t < BASE:
                    paid.add(t - PAY)
                elif abs(t) < PAY:
                    patch &= ~(1 << abs(t))
                    if anchor[abs(t)] != (t > 0):
                        patch |= 1 << abs(t)
        lower = branch.base + sum(branch.weights[j] for j in paid)
        work.charge("component_tests", len(seed.components))
        for _, items in seed.components:
            residual = tuple(row for need, row in items
                             if need <= selected and paid.isdisjoint(row))
            lower += minimum(residual)
        answers.append((lower - seed.loss, patch))
    minimum.cache_clear()
    return inputs, answers


def product_rows(branch):
    """Check local optima and assign each changing coordinate to a single block."""
    seed = branch.seed.index
    work = branch.work
    owners, choices = {}, []
    active = set()
    reference = extended(seed.reference, branch.prefs)
    for k, (inputs, entries) in enumerate(branch.tables):
        require(active.isdisjoint(inputs))
        active.update(inputs)
        # Identical outputs need only the largest demand setting in their class.
        largest = defaultdict(int)
        for s, answer in enumerate(entries):
            largest[answer] |= s
        options = []
        for (increase, mask), s in largest.items():
            require(entries[s] == (increase, mask))
            selected = subset(inputs, s)
            x = assignment(seed.reference, mask)
            z = extended(x, branch.prefs)
            work.charge("witness", len(branch.rows) + len(branch.chunks))
            require(all(satisfies(c, z) for c in branch.rows))
            require(cost(branch.chunks, branch.votes, x) == seed.loss + increase)
            changes = {i for i in reference if z[i] != reference[i]}
            changes.update(BASE + j for j in selected)
            for i in changes:
                require(owners.setdefault(i, k) == k)
            options.append(changes)
        choices.append(options)

    rows = list(branch.rows)
    reference.update({BASE + j: False for j in active})
    for j in sorted(branch.primary_inputs):
        prefix = (-BASE-j,) if j in active else ()
        rows.extend(prefix + (t,) for t in branch.chunks[j][2:4])
    return reference, rows, owners, choices, active


class Branch:
    """One conditional model with a nonnegative sum of triggered charges."""

    def __init__(self, seed, require_reach):
        self.seed = seed
        self.work = Work()
        self.require_reach = require_reach
        self.chunks = seed.problem.chunks
        self.votes = seed.problem.a.total
        self.base, self.prefs, self.weights = objective(self.chunks, self.votes)
        require(max(seed.index.reference) < PAY and PAY + len(self.prefs) < BASE)
        require(BASE + len(self.chunks) < TRUE)
        self.rows = seed.clauses + [tuple(c) + (PAY+j,) for j, group in enumerate(self.prefs)
                                    for c in group]
        self.reserved = set().union(*(ids for ids, _ in seed.index.components))
        self.tables = primary(seed.index)
        self.primary_inputs = set(seed.index.requests)
        if require_reach:
            self.rows.append((REACH,))
            more = {j for j in seed.newer if self.chunks[j][2] == REACH}
            require(self.primary_inputs.isdisjoint(more))
            self.tables[0] = reachable(self, more)
            self.primary_inputs.update(more)
        require(self.primary_inputs <= seed.newer)
        self.extend()
        self.terms = self.prices()
        self.mapping = digest([sorted(self.domain),
                               sorted((sorted(g), d) for g, d in self.terms.items())])
        require(self.mapping == EXPECTED[require_reach])

    def extend(self):
        """Lift independently forced signs through the verified base choices."""
        reference, rows, owners, choices, active = product_rows(self)
        extra = sorted(self.seed.newer - self.primary_inputs)
        full = (1 << len(extra)) - 1
        forced = propagate(self.chunks, [{j} for j in extra], self.rows, self.work)
        flips = {}
        for i, value in reference.items():
            if i in owners or i - PAY in self.reserved:
                continue
            change = forced.get(-i if value else i, 0)
            if change:
                flips[i] = change
        for k, j in enumerate(extra):
            selector = TRUE + 1 + k
            reference[selector] = False
            flips[selector] = 1 << k
            rows.extend((-selector, t) for t in self.chunks[j][2:4])

        # If an outside request forces both literals of a caller's presence
        # conjunction, we may charge and use the corresponding old choice.
        implied = {j: forced.get(r, 0) & forced.get(g, 0)
                   for j in active for r, g in [self.chunks[j][2:4]]}
        allowed = []
        for k, options in enumerate(choices):
            permits = []
            for patch in options:
                mask = full
                for j in active:
                    if owners[BASE+j] == k and BASE+j not in patch:
                        mask &= ~implied[j]
                permits.append(mask)
            allowed.append(permits)
        failures = obstructions(rows, reference, owners, choices, flips, allowed,
                                len(extra), self.work)
        accepted = compatible(extra, failures)
        self.domain = self.primary_inputs | accepted
        self.translations = {}
        self.patches = {}
        self.additional = defaultdict(set)
        for k, j in enumerate(extra):
            if j not in accepted:
                continue
            self.translations[j] = {i for i, triggers in implied.items() if triggers >> k & 1}
            self.patches[j] = sum(1 << i for i, mask in flips.items() if i < PAY and mask >> k & 1)
            for i, mask in flips.items():
                if PAY <= i < BASE and mask >> k & 1:
                    self.additional[i-PAY].add(j)

    def prices(self):
        result = Counter()
        for inputs, table in self.tables:
            for group, price in coverage(table, inputs).items():
                lifted = group | {j for j, forced in self.translations.items() if group & forced}
                result[lifted] += price
        for payer, conditions in self.additional.items():
            result[frozenset(conditions)] += self.weights[payer]
        require(all(price > 0 for price in result.values()))
        return dict(result)

    def model(self, selected):
        """Return the exact loss numerator and a satisfying canonical assignment."""
        chosen = set(selected)
        require(chosen <= self.domain)
        patch = 0
        base = chosen & self.primary_inputs
        for j in chosen - self.primary_inputs:
            base.update(self.translations[j])
            patch |= self.patches[j]
        _, changes = wires(self.tables, base)
        require(not changes & patch)
        x = assignment(self.seed.index.reference, changes | patch)
        loss = self.seed.index.loss + sum(v for g, v in self.terms.items() if g & chosen)
        require(not self.require_reach or not x[-REACH])
        require(all(satisfies(c, x) for c in self.seed.clauses))
        require(cost(self.chunks, self.votes, x) == loss)
        model = x | {TRUE: True}
        require(all(model[abs(t)] == (t > 0) for j in chosen for t in self.chunks[j][2:4]))
        return loss, x
