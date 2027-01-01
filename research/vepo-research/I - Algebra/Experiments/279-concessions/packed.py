"""All minimal unsafe sets of unit reductions off a verified frontier."""
from collections import Counter
from deadlines import compile_caps
from functools import lru_cache

from crosscost import score
from progress import _bits
from tieboxes import boxes,holes


def expand(region,flags,old,root):
    """Copy just this accepted reverse language, identifying each handle with a vertex."""
    _,m,w,_ = region.graph
    live = {root}
    for k in range(root,1,-1):
        if k in live:
            live.update(c for e,c in old[k][1])
    ps,mm,ww,tags = [],{},{},{}
    vertex = {1:-1}
    for j in sorted(live-{1}):
        pending = []
        for edge,i in old[j][1]:
            a = vertex[i]
            pending.append((a,m[edge],w[edge],0))
            mark = flags.get(region.origin.get(edge))
            if mark:
                mid = len(ps)
                ps.append([a])
                mm[a,mid],ww[a,mid] = 0,0
                tags[a,mid] = 0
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
    stats = Counter()
    available = dict(states=100000,terms=2000000,moves=250000)
    def absorb(values):
        out = []
        incidence = {}
        union = 0
        for x in sorted(set(values),key=lambda v:(v.bit_count(),v)):
            bits = (1<<len(out))-1
            for i in _bits(union & ~x):
                if not bits:
                    break
                stats['tests'] += 1
                if stats['tests']>checks:
                    raise OverflowError(("absorption checks",dict(stats)))
                bits &= ~incidence[i]
            if bits:
                continue
            union |= x
            for i in _bits(x):
                incidence[i] = incidence.get(i,0)|(1<<len(out))
            out.append(x)
            stats['terms_saved'] += 1
            if stats['terms_saved']>terms:
                raise OverflowError(("provenance terms",dict(stats)))
        return tuple(out)

    gap_terms,all_terms = [],[]
    for ix,(root,(b,h,_)) in enumerate(zip(heads,gaps+region.points)):
        if root<2:
            continue
        ps,m,w,tags = expand(region,flags,old,root)
        nodes,(r,),usage = compile_caps(ps,m,w,[(b,h)],limit=available['states'],
                                        terms=available['terms'],moves=available['moves'])
        for key,amount in zip(('states','moves','terms'),usage):
            stats[key] += amount
            available[key] -= amount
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
        if ix<len(gaps):
            gap_terms.extend(minima[r])
        all_terms.extend(minima[r])
    weak = absorb(gap_terms)
    strong = absorb(all_terms)
    return jobs,weak,strong,dict(stats,eligible=len(flags),screen=screen)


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
