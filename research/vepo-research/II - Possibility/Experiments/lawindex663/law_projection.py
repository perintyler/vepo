"""Project caller requests in batches and dualize their sufficient-law terms."""

from collections import defaultdict
from itertools import product
from math import prod

from attached_rules import TRUE
from caller_projection import OFFSET, Projection, eliminate, fold, refine
from migration_check import require
from order_blocks import Work
from products import bits


FLAG = 100000


def minimal(rows, work):
    result = set()
    for row in sorted(rows, key=lambda r: (len(r), sorted(r))):
        work.charge("subset", len(result))
        if not any(other <= row for other in result):
            result.add(row)
    return result


def dual(terms, work):
    """To disable every term, omit at least one option from each."""
    family = {frozenset()}
    for term in sorted(minimal(terms, work), key=lambda t: (len(t), sorted(t))):
        work.charge("expand", len(family)*len(term), 200000)
        candidates = set()
        for current in family:
            for i in term:
                work.charge("cells", len(current)+1, 2000000)
                candidates.add(current | {i})
        family = minimal(candidates, work)
    return family


def batches(base, full, work):
    groups, _, before, after = refine(base, full)
    choices = defaultdict(list)
    for j in sorted(groups):
        choices[groups[j]].append(j)
    pending = {}
    for edge in after:
        work.charge("compare", len(before))
        if any(e & edge == e for e in before):
            continue
        row = tuple(bits(edge))
        parts = [choices[b] for b in row]
        work.charge("requests", prod(map(len, parts)), 200000)
        work.charge("ids", sum(map(len, parts)), 1000000)
        pending[row] = {j for part in parts for j in part}

    while pending:
        work.charge("batches", 1, 64)
        callers, chunk = set(), []
        while pending and len(chunk) < 16:
            work.charge("pack", len(pending))
            row = min(pending, key=lambda r: (-len(callers & pending[r]),
                                               len(pending[r] - callers), r))
            callers.update(pending.pop(row))
            chunk.append([choices[b] for b in row])
        yield callers, chunk


def joint(variables, base, options, observed, callers, work):
    """Keep only the negative selectors of the batch and all law flags."""
    rows = sorted(base)
    rows.extend((-OFFSET-j, t) for j in sorted(callers) for t in observed[j])
    rows.extend((-FLAG-i, *row) for i, row in enumerate(options))
    selectors = {OFFSET+j for j in callers}
    pending, rows, _ = eliminate(variables, rows, work, 100)
    rows, alias = fold(rows, selectors)
    pending, rows, _ = eliminate(pending, rows, work, 1000000)
    if pending:
        raise OverflowError("law projection pivot")
    rows, last = fold(rows, set(alias.values()))
    group = {j: last[alias[OFFSET+j]] for j in callers}
    masks = {g: 1 << i for i, g in enumerate(sorted(set(group.values())))}
    edges = []
    for row in rows:
        require(all(-t in masks or FLAG <= -t < FLAG+len(options) for t in row))
        edge = sum(masks[-t] for t in row if -t in masks)
        require(edge)
        edges.append((edge, frozenset(-t-FLAG for t in row if -t >= FLAG)))
    return {j: masks[g] for j, g in group.items()}, edges


class LawProjection:
    def __init__(self, variables, fixed, extra, observed):
        self.variables = set(variables)
        self.base = set(map(tuple, fixed))
        self.options = sorted(set(map(tuple, extra)))
        self.observed = {j: tuple(row) for j, row in observed.items()}
        require(all(type(j) is int and 0 <= j < FLAG-OFFSET for j in observed))
        require(FLAG+len(self.options) < TRUE)
        self.full = Projection(self.variables, sorted(self.base.union(self.options)), self.observed)
        self.weak = Projection(self.variables, sorted(self.base), self.observed)
        work = self.work = Work()
        resolution = self.resolution = Work()
        cuts = set()
        for callers, chunk in batches(self.weak, self.full, work):
            groups, edges = joint(self.variables, self.base, self.options,
                                  self.observed, callers, resolution)
            seen = set()
            for parts in chunk:
                for request in product(*parts):
                    work.charge("labels", len(request), 2000000)
                    mask = sum({groups[j] for j in request})
                    if mask in seen:
                        continue
                    seen.add(mask)
                    work.charge("match", len(edges))
                    terms = {term for edge, term in edges if edge & mask == edge}
                    require(terms and frozenset() not in terms)
                    cuts.update(dual(terms, work))
        self.cuts = minimal(cuts, work)
        require(all(self.cuts))


def complete(projection, request):
    """Extend a positive request to a maximal one before reversing both folds."""
    require(request <= projection.observations.keys())
    group = projection.group
    selected = {group[j] for j in request}
    adjacent = defaultdict(list)
    for row in projection.edges:
        if selected.issuperset(row):
            return None
        for i in row:
            adjacent[i].append(row)
    work = Work()
    for i in sorted(set(group.values()) - selected):
        work.charge("check_edges", sum(map(len, adjacent[i])))
        selected.add(i)
        if any(selected.issuperset(row) for row in adjacent[i]):
            selected.remove(i)
    active = {j for j, g in group.items() if g in selected}
    return projection.witness(active, work)
