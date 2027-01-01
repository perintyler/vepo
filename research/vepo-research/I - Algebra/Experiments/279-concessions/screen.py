"""All minimal unsafe sets of unit reductions off a verified frontier."""
from collections import Counter
from functools import lru_cache

from crosscost import score
from progress import _bits
from tieboxes import boxes,holes


def expand(region,flags):
    parents,m,w,_ = region.graph
    ps,mm,ww,tags = [],{},{},{}
    vertex = {-1:-1}
    for j,row in enumerate(parents):
        pending = []
        for i in row:
            edge = i,j
            a = vertex[i]
            pending.append((a,m[edge],w[edge],0))
            mark = flags.get(region.origin.get(edge))
            if mark:
                mid = len(ps)
                ps.append([a])
                mm[a,mid],ww[a,mid] = 0,0
                pending.append((mid,m[edge],w[edge]-1,mark))
        vertex[j] = b = len(ps)
        ps.append([a for a,_,_,_ in pending])
        for a,mask,duration,tag in pending:
            mm[a,b],ww[a,b],tags[a,b] = mask,duration,tag
    return ps,mm,ww,tags


def obstructions(region,*,terms=100000,checks=2000000):
    jobs = sorted(e for e,w in region.prices.items() if w and e not in region.used)
    flags = {e:1<<i for i,e in enumerate(jobs)}
    if not jobs or region.graph is None:
        return jobs,(),(),{}
    ps,m,w,_ = region.graph
    low = {e:v-int(region.origin.get(e) in flags) for e,v in w.items()}
    top = sum(w.values())
    cap = top,top,score(Counter(f for z in m.values() for f in _bits(z)))
    gaps = holes(region.points,cap)
    old,heads,screen = boxes(ps,m,low,gaps+region.points)
    live = set(heads)
    eligible = set()
    for k in reversed(range(2,len(old))):
        if k in live:
            for e,child in old[k][1]:
                live.add(child)
                eligible.add(region.origin.get(e))
    flags = {e:f for e,f in flags.items() if e in eligible}
    ps,m,w,tags = expand(region,flags)
    nodes,roots,stats = boxes(ps,m,w,gaps+region.points)
    stats.update(eligible=len(flags),screen=screen)
    stats.update(terms_saved=0,tests=0)

    def absorb(values):
        out = []
        for x in sorted(set(values),key=lambda v:(v.bit_count(),v)):
            for z in out:
                stats['tests'] += 1
                if stats['tests']>checks:
                    raise OverflowError("absorption checks")
                if x&z==z:
                    break
            else:
                out.append(x)
                stats['terms_saved'] += 1
                if stats['terms_saved']>terms:
                    raise OverflowError("provenance terms")
        return tuple(out)

    empty,minima = [False,True],[(),()]
    for _,row in nodes[2:]:
        absent = False
        sets = []
        for e,k in row:
            flag = tags[e]
            if not flag:
                absent |= empty[k]
                sets.extend(minima[k])
            elif empty[k]:
                sets.append(flag)
            else:
                sets.extend(flag|x for x in minima[k])
        empty.append(absent)
        minima.append(absorb(sets))
    weak = absorb(x for k in roots[:len(gaps)] for x in minima[k])
    strong = absorb(x for k in roots for x in minima[k])
    return jobs,weak,strong,stats


def block(conflicts,limit=100000):
    """A minimum-cardinality set of jobs to withhold."""
    @lru_cache(maxsize=limit)
    def solve(rows):
        nonlocal limit
        if not rows:
            return 0
        limit -= 1
        if limit<0:
            raise OverflowError("hitting set nodes")
        def trial(i):
            bit = 1<<i
            return bit|solve(tuple(z for z in rows if not bit&z))
        return min((trial(i) for i in _bits(rows[0])),key=lambda x:(x.bit_count(),x))
    answer = solve(tuple(sorted(conflicts,key=int.bit_count)))
    solve.cache_clear()
    return answer
