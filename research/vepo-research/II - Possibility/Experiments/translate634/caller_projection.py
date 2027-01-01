"""Project positive caller requests to minimal conflicts and recover maximal witnesses."""

from collections import Counter, defaultdict
from itertools import product
from math import prod

from attached_inverse import satisfies
from attached_rules import TRUE
from migration_check import require
from order_blocks import Work
from products import bits


OFFSET = 10000


def eliminate(variables, clauses, work, cutoff):
    """Resolve cheapest switches first. Keep only subsumption-minimal clauses."""
    at = defaultdict(set)
    watched = defaultdict(set)
    watch = {}
    active = set()
    cells = 0

    def remove(row):
        nonlocal cells
        active.remove(row)
        cells -= len(row)
        for t in row:
            at[t].remove(row)
        watched[watch.pop(row)].remove(row)

    def insert(literals):
        nonlocal cells
        terms = set(literals) - {-TRUE}
        if TRUE in terms or any(-t in terms for t in terms):
            return
        require(terms)
        row = tuple(sorted(terms))
        if row in active:
            return
        # A smaller clause must have its watched literal in the new row.
        for t in row:
            work.charge("forward", len(watched[t]))
            if any(len(c) < len(row) and terms.issuperset(c) for c in watched[t]):
                return
        pivot = min(row, key=lambda t: len(at[t]))
        work.charge("backward", len(at[pivot]))
        for other in list(at[pivot]):
            if terms.issubset(other):
                remove(other)
        if len(active) >= 100000 or cells + len(row) > 1000000:
            raise OverflowError("resolution rows")
        watched[pivot].add(row)
        watch[row] = pivot
        active.add(row)
        cells += len(row)
        for t in row:
            at[t].add(row)

    for clause in clauses:
        insert(clause)
    pending = set(variables)
    archive = []

    def priority(i):
        a, b = len(at[i]), len(at[-i])
        return a*b, a+b, i

    while pending:
        work.charge("order", len(pending))
        i = min(pending, key=priority)
        if priority(i)[0] > cutoff:
            break
        pending.remove(i)
        positive, negative = sorted(at[i]), sorted(at[-i])
        work.charge("pairs", len(positive)*len(negative), 1000000)
        work.charge("archive", len(positive), 200000)
        work.charge("literals", sum(map(len, positive)), 1000000)
        archive.append((i, positive))
        for row in positive + negative:
            remove(row)
        for left in positive:
            for right in negative:
                work.charge("resolve", len(left)+len(right))
                insert((set(left) | set(right)) - {i, -i})
    return pending, sorted(active), archive


def fold(rows, selectors):
    """Selectors with identical negative links enter the formula only by their OR."""
    links = defaultdict(set)
    for row in rows:
        for t in row:
            if abs(t) in selectors:
                require(t < 0)
                links[-t].add(tuple(x for x in row if x != t))
    representatives = {}
    alias = {i: representatives.setdefault(frozenset(links[i]), i) for i in sorted(selectors)}
    folded = {tuple(sorted(-alias[-t] if -t in alias else t for t in row)) for row in rows}
    require(all(len(set(row)) == len(row) for row in folded))
    return sorted(folded), alias


class Projection:
    """For maximal sets each selected OR group must be selected in full."""

    def __init__(self, variables, clauses, observations):
        self.work = Work()
        self.variables = set(variables)
        self.clauses = clauses
        self.observations = observations
        selectors = {OFFSET+j for j in observations}
        require(all(0 < i < OFFSET for i in variables))
        require(all(OFFSET <= i < TRUE for i in selectors))
        conditions = [(-OFFSET-j, t) for j in sorted(observations) for t in observations[j]]
        rows = list(clauses) + conditions
        allowed = self.variables | selectors | {TRUE}
        require(all(abs(t) in allowed for row in rows for t in row))
        pending, rows, first = eliminate(variables, rows, self.work, 100)
        rows, alias = fold(rows, selectors)
        pending, rows, second = eliminate(pending, rows, self.work, 1000000)
        require(not pending and all(-t in selectors for row in rows for t in row))
        self.archive = first + second
        rows, last = fold(rows, set(alias.values()))
        self.group = {j: last[alias[OFFSET+j]] for j in observations}
        self.edges = [tuple(-t for t in row) for row in rows]

    def witness(self, selected, work):
        require(selected <= self.observations.keys())
        values = {TRUE: True}
        values.update({OFFSET+j: j in selected for j in self.observations})
        for i, positive in reversed(self.archive):
            work.charge("extend", sum(map(len, positive)))
            values[i] = False
            values[i] = any(not satisfies(c, values) for c in positive)
        work.charge("check", sum(map(len, self.clauses)))
        require(all(satisfies(c, values) for c in self.clauses))
        active = {j for j, pair in self.observations.items()
                  if all(values[abs(t)] == (t > 0) for t in pair)}
        require(active == selected)
        return {i: values[i] for i in self.variables}


def refine(left, right):
    """Refine both partitions. Expand one forbidden edge over its possible subgroups."""
    require(left.observations == right.observations)
    groups = {}
    labels = {}
    for j in sorted(left.group):
        pair = left.group[j], right.group[j]
        labels[j] = groups.setdefault(pair, 1 << len(groups))

    def expand(projection):
        parts = defaultdict(set)
        for j, group in projection.group.items():
            parts[group].add(labels[j])
        edges = []
        cells = 0
        for row in projection.edges:
            choices = [sorted(parts[t]) for t in row]
            size = prod(map(len, choices))
            cells += size*len(row)
            if len(edges)+size > 100000 or cells > 1000000:
                raise OverflowError("common refinement")
            edges.extend(map(sum, product(*choices)))
        domain = set(labels.values())
        require(all(t and set(bits(t)) <= domain for t in edges))
        return sorted(edges)

    return labels, Counter(labels.values()), expand(left), expand(right)
