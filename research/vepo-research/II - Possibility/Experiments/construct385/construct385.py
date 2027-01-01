from proof384 import targets
from packs382 import packs
from context366 import data
from detour import HINTS
from splice_proof import *
def discover(labels, clauses, work, *, width=8, hints=(), blocked=(), augment=False):
    """Return a certified group library, or raise on incomplete discovery."""
    require(type(width) is int and 1 <= width <= 8)
    require(labels and all(0 < v <= 15000 and 0 < len(row) <= width
                           for v, row in labels.items()))
    require(all(row and all(abs(x) in labels for x in row) for row in clauses))
    n = max(labels)
    active = peel(set(labels), clauses, work)
    tests = {frozenset(t) for t in hints}
    require(all(t and t <= labels.keys() and files(t, labels) <= width for t in tests))
    while files(active, labels) > width:
        work.charge("rounds", 1, 20)
        groups = {t & active for t in tests if len(t & active) > 1}
        rows = obstruction(n, clauses, active, sorted(groups, key=sorted), work)
        rows.extend([-(2*n+i) for i in sorted(b)] for b in blocked if b <= active)
        facts, bad = propagate(n, rows, active, work)
        remaining = set()
        work.charge("capacity", len(active)**2)
        for v in active:
            if not (bad >> v) & 1:
                possible = {i for i in active if not (facts[-(2*n+i)] >> v) & 1}
                if files(possible, labels) > width:
                    remaining.add(v)
        before = len(tests)
        work.charge("forced", len(remaining)**2)
        for v in remaining:
            tied = frozenset(i for i in remaining if (facts[2*n+i] >> v) & 1)
            if len(tied) > 1 and files(tied, labels) <= width:
                tests.add(tied)
        if remaining == active and len(tests) == before:
            if not augment:
                raise ValueError(sorted(active))
            tests.update(t for t in packs(active, labels) if len(t)>1)
            augment = False
        active = remaining
    return tests

if __name__=='__main__':
    V,C,rep,R,L=data()
    B=targets()
    for augment in (False,True):
        w=Work()
        try:T=discover(L,R,w,width=2,hints=HINTS,blocked=B,augment=augment)
        except (OverflowError,ValueError)as e:
            print('open',str(e),w);continue
        print("done",augment,len(T),w);break
