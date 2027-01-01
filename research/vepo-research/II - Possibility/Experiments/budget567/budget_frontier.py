"""Join independent block choices, certifying multiplicities under a byte cap.

Records are (signed distance change, reduced cost, count, witness, margin).
The margin bounds extra distance required to realize a hidden equal-score tie.
"""

from bisect import bisect_right
from hashlib import sha256

from migration_check import require
from source_ordinal import digest


INF = 10**18
SCORES = "cf695606ee00249ee0d361704b71fcb7cfb09e64ccb830f11fb3e1e02a12ae13"
COUNTS = "c1f12b46b0051c79bb1026cf35f2d8717d3b5c9d8baab1fc1a5528b90c872f4c"


def trim(table, price):
    """Keep only strict improvements in original loss as distance increases."""
    best = None
    out = []
    for h in sorted(table):
        c, n, y, gap = table[h]
        loss = c - price*h
        if best is None or loss < best:
            best = loss
            out.append((h, c, n, y, gap))
        elif loss == best and h-out[-1][0] < out[-1][-1]:
            out[-1] = (*out[-1][:4], h-out[-1][0])
    return out


def join(tables, price, cap, end, work):
    """Apply each factor once. Keep signed lower bounds on the remaining distance."""
    groups = []
    margin = INF
    for table in tables:
        group = trim({h: (c, n, y, INF) for h, (c, n, y) in table.items() if c <= cap}, price)
        require(group)
        work.charge("options", len(group), 25000)
        if len(group) == 1 and group[0][:4] == (0, 0, 1, 0):
            margin = min(margin, group[0][-1])
        else:
            groups.append(group)
        del table

    groups.sort(key=lambda rows: (-len(rows), rows[-1][0]-rows[0][0]))
    suffix = sum(rows[0][0] for rows in groups)
    frontier = [(0, 0, 1, 0, margin)]
    for rows in groups:
        suffix -= rows[0][0]
        work.charge("pairs", len(frontier)*len(rows))
        costs = {}
        for h, c, n, y, gap in frontier:
            for d, u, k, z, extra in rows:
                if h+d+suffix > end:
                    break
                if c+u > cap:
                    continue
                old = costs.get(h+d)
                if old is None or c+u < old[0]:
                    if old is None and 2*len(costs)+len(frontier) >= 365000:
                        raise OverflowError("budget table")
                    costs[h+d] = (c+u, n*k, y | z, min(extra, gap))
                elif c+u == old[0]:
                    costs[h+d] = (old[0], old[1]+n*k, min(y | z, old[2]),
                                  min(old[3], extra, gap))
        work.charge("visited", len(costs))
        frontier = trim(costs, price)
        work["peak"] = max(work["peak"], len(costs)+len(frontier))
    return frontier


def locate(rows, limit):
    return bisect_right(rows, limit, key=lambda row: row[0])-1


def certify(rows, price, cap, end):
    """Check declared cost coverage, count margins and the two independent digests."""
    scores = []
    counts = []
    clearance = INF
    for limit in range(end+1):
        i = locate(rows, limit)
        require(i >= 0)
        h, c, n, _, gap = rows[i]
        slack = limit-h
        require(slack < gap and c+price*slack <= cap)
        clearance = min(clearance, gap-slack)
        scores.append(sha256(str(c-price*h).encode()).hexdigest())
        counts.append(n)
    require(digest(scores) == SCORES and digest(counts) == COUNTS)
    return dict(queries=len(counts), distinct=len(set(scores)), ties=sum(n > 1 for n in counts),
                maximum=max(counts), clearance=clearance, scores=SCORES, counts=COUNTS)
