from splice_proof import *
def discover(labels, clauses, work, width):
    """Return a certified group library, or raise on incomplete discovery."""
    require(labels and all(0 < v <= 15000 and 0 < len(row) <= width
                           for v, row in labels.items()))
    require(all(row and all(abs(x) in labels for x in row) for row in clauses))
    n = max(labels)
    active = peel(set(labels), clauses, work)
    tests = set()
    while files(active, labels) > width:
        work.charge("rounds", 1, 20)
        groups = {t & active for t in tests if len(t & active) > 1}
        rows = obstruction(n, clauses, active, sorted(groups, key=sorted), work)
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
            raise ValueError("could not certify width-bounded steps")
        active = remaining
    return tests
