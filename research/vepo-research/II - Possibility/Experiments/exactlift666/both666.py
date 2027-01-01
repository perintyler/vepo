"""Project positive caller requests to minimal conflicts and recover maximal witnesses."""

from collections import Counter, defaultdict
from itertools import product, combinations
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
    lengths = Counter()

    def remove(row):
        nonlocal cells
        active.remove(row)
        lengths[len(row)]-=1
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
        if len(row)<=9 and sum(len(watched[t]) for t in row)>(1<<len(row)):
            for k in range(1,len(row)):
                if not lengths[k]:continue
                for part in combinations(row,k):
                    work.charge('forward',1)
                    if part in active:return
        else:
            for t in row:
                work.charge('forward',len(watched[t]))
                if any(len(c)<len(row) and terms.issuperset(c) for c in watched[t]):return
        pivot=min(row,key=lambda t:len(at[t]))
        if any(k>len(row) and n>0 for k,n in lengths.items()):
            work.charge('backward',len(at[pivot]))
            for other in list(at[pivot]):
                if terms.issubset(other):remove(other)
        if len(active) >= 100000 or cells + len(row) > 1000000:
            raise OverflowError("resolution rows")
        watched[pivot].add(row)
        watch[row] = pivot
        active.add(row)
        lengths[len(row)]+=1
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
        work.charge("negative",len(negative),200000)
        work.charge("other",sum(map(len,negative)),1000000)
        archive.append((i,positive,negative))
        for row in positive + negative:
            remove(row)
        for left in positive:
            for right in negative:
                work.charge("resolve", len(left)+len(right))
                insert((set(left) | set(right)) - {i, -i})
    return pending, sorted(active), archive



