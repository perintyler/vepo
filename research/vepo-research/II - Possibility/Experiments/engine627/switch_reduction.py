"""Preserve one maximum by substituting signed physical switches."""

from collections import Counter, defaultdict

from attached_rules import TRUE
from migration_check import require
from price_choice import ChoiceDiagram
from price_pruning import refuted, simplify_prices
from residual_search import Infeasible
from weighted_buckets import optimize


def add(score, signed, weight):
    """Expand complemented indicators in an integer multilinear polynomial."""
    term = set(signed) - {TRUE}
    if -TRUE in term or any(-t in term for t in term) or not weight:
        return
    negative = next((t for t in term if t < 0), None)
    if negative is None:
        score[tuple(sorted(term))] += weight
    else:
        rest = term - {negative}
        add(score, rest, weight)
        add(score, rest | {-negative}, -weight)


def substitute(rows, score, mapping, work):
    def apply(t):
        return mapping.get(t, t) if t > 0 else -mapping.get(-t, -t)

    result = set()
    for row in rows:
        work.charge("literals", len(row))
        clause = {apply(t) for t in row} - {-TRUE}
        if TRUE in clause or any(-t in clause for t in clause):
            continue
        if not clause:
            raise Infeasible()
        result.add(tuple(sorted(clause)))
    values = Counter()
    for term, weight in score.items():
        add(values, map(apply, term), weight)
    return sorted(result), Counter({r: a for r, a in values.items() if a})


def options(variables, score, rows, work):
    """Return an independent set of safe substitutions, at most one per switch."""
    units = {}
    occurs = defaultdict(list)
    near = defaultdict(set)
    for row in rows:
        if len(row) == 1:
            t = row[0]
            val = TRUE if t > 0 else -TRUE
            if units.setdefault(abs(t), val) != val:
                raise Infeasible()
        work.charge("adjacency", len(row)**2)
        for t in row:
            occurs[t].append(row)
            near[abs(t)].update(map(abs, row))
    if units:
        work["fixed"] += len(units)
        return units

    loss = Counter()
    for term, a in score.items():
        if len(term) == 2:
            for j in term:
                loss[j if a < 0 else -j] += abs(a)
                near[j].update(term)
    candidates = []
    for j in variables:
        for s in (j, -j):
            gain = score[j,]*(1 if s > 0 else -1) - loss[s]
            if gain < 0:
                continue
            blockers = occurs[-s]
            if not blockers:
                t = TRUE
            elif len(blockers) == 1 and len(blockers[0]) == 2:
                # s implies t. Whenever t holds we can safely turn s on.
                t = next(i for i in blockers[0] if i != -s)
            else:
                continue
            candidates.append((t != TRUE, len(near[j]), j, s, t))
    excluded = set()
    mapping = {}
    for _, _, j, s, t in sorted(candidates):
        if j in excluded:
            continue
        mapping[j] = t if s > 0 else -t
        excluded.update(near[j])
        excluded.add(j)
        work["pure" if t == TRUE else "equal"] += 1
    return mapping


def reduced_maximum(variables, clauses, pairs, weights, work, *, extra=24):
    """Optimize and lift. Tied assignments and nonoptimal scores need not survive."""
    require(len(pairs) == len(weights) and all(type(w) is int for w in weights))
    require(all(type(i) is int and 0 < i < TRUE for i in variables))
    require(all(len(row) == 2 for row in pairs))
    for row in list(clauses) + list(pairs):
        require(all(type(t) is int and (abs(t) == TRUE or abs(t) in variables) for t in row))
    hard, terms = simplify_prices(clauses, pairs, work)
    linear = refuted(hard, [tuple(-s for s in term) for term in terms], work)
    score = Counter()
    for term, a, proof in zip(terms, weights, linear, strict=True):
        if proof and len(term) == 2:
            # At least one literal holds. Their product equals their sum minus one.
            work["linear"] += 1
            add(score, [term[0]], a)
            add(score, [term[1]], a)
            add(score, [], -a)
        else:
            add(score, term, a)
    rows, score = substitute(hard, score, {}, work)
    remaining = set(variables)
    history = []
    while mapping := options(remaining, score, rows, work):
        require(mapping.keys() <= remaining and not set(map(abs, mapping.values())) & mapping.keys())
        history.append(mapping)
        rows, score = substitute(rows, score, mapping, work)
        remaining.difference_update(mapping)

    work.update(passes=len(history), variables=len(remaining), rows=len(rows), terms=len(score))
    keys = sorted(term for term in score if term)
    reduced = [t if len(t) == 2 else (t[0], TRUE) for t in keys]
    value, x = optimize(remaining, rows, reduced, [score[t] for t in keys], work,
                        diagram_type=ChoiceDiagram, extra=extra)
    value += score[()]
    x[TRUE] = True

    def holds(t):
        return x[abs(t)] == (t > 0)

    for mapping in reversed(history):
        x.update({j: holds(t) for j, t in mapping.items()})
    require(all(any(map(holds, row)) for row in clauses))
    require(value == sum(a for t, a in zip(pairs, weights) if all(map(holds, t))))
    del x[TRUE]
    return value, x
