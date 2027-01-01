from collections import Counter,deque
from math import inf
from git_replay import TIP,git
from stream_unbounded import invariant, bfs
from mask import hints,proof
from history import prefixes


def projected(rows,I):
    labels=sorted({*I,*rows}.union(*(set(ns) for ns in rows.values())))
    rank={x:i for i,x in enumerate(labels)}
    return ([[rank[y] for y in rows.get(x,())] for x in labels],
            [rank[x] for x in labels if x not in rows],[rank[x] for x in I],labels)


def check(rows,I,stats):
    partial,pending,query,labels=projected(rows,I)
    stats['calls']+=1
    stats['vertices']+=len(labels)
    stats['arcs']+=sum(map(len,partial))
    stats['max_pending']=max(stats['max_pending'],len(pending))
    assert stats['calls']<=20000 and stats['vertices']<=6000000
    return invariant(partial,pending,query)


def answer(rows,I):
    g,pending,q,names=projected(rows,I)
    a,b=[bfs(g,x) for x in q]
    heads=tuple(x for x,j,d in zip(I,q,[b,a]) if d[j]==inf)
    cost,index=min((p+r,k) for k,(p,r) in enumerate(zip(a,b)))
    base=names[index] if cost!=inf else None
    return heads,base if len(heads)==2 else None,base


def ordinary(g,I):
    for k,known,p in prefixes(g,I):
        if p is None:
            yield k
            return
        if len(p)<2 or sum(map(len,known.values()))>4*k:
            continue
        partial=[known.get(i,()) for i in range(len(g))]
        a,b=[bfs(partial,x) for x in I]
        # Labels here are sparse. Use array indexed by global order below.
        if a[I[1]]==b[I[0]]==inf and any((a[v]==inf)!=(b[v]==inf) for v in p):
            continue
        if min(a[v]+b[v] for v in known)<1+min(min(a[v],b[v]) for v in p):
            yield k
            return


def trim(rows,I,remove):
    seen=set(I)
    queue=list(I)
    for v in queue:
        if v==remove:
            continue
        for w in rows.get(v,()):
            if w not in seen:
                queue.append(w)
                seen.add(w)
    return {v:rows[v] for v in queue if v!=remove and v in rows}


def minimum_subset(rows,I,order,stats):
    for v in order:
        if v in rows and v not in I:
            smaller=trim(rows,I,v)
            if check(smaller,I,stats):
                rows=smaller
    assert all(not check(trim(rows,I,v),I,stats) for v in rows), (I,[(v,v in I) for v in rows if check(trim(rows,I,v),I,stats)])
    return rows


def test(g,I,stats,totals):
    ordinary_size=next(ordinary(g,I))
    opened={}
    queue=list(I)
    known=set(I)
    for v in queue:
        opened[v]=g[v]
        if len(opened)==ordinary_size:
            break
        for u in g[v]:
            if u not in known:
                known.add(u)
                queue.append(u)
    assert len(opened)==ordinary_size and check(opened,I,stats)
    expected=answer(g,I)
    assert answer(opened,I)==expected
    forward=minimum_subset(opened,I,tuple(opened),stats)
    back=minimum_subset(opened,I,tuple(reversed(opened)),stats)
    best=min((forward,back),key=len)
    bits=list(hints(g.__getitem__,best,tips=I))
    received,=hints(g.__getitem__,range(len(best)),iter(bits),tips=I)
    assert received==best
    assert check(received,I,stats) and answer(received,I)==expected
    if len(best)<40:
        assert proof(received,I)==expected
        totals['independent']+=1
    # One mutation, checked independently of agreement about which rows to open.
    wrong=bits.copy()
    if wrong:
        wrong[len(wrong)//2]^=1
        try:
            mutated,=hints(g.__getitem__,range(len(best)),iter(wrong),tips=I)
        except ValueError:
            totals['malformed']+=1
        else:
            if check(mutated,I,stats):
                assert answer(mutated,I)==expected
                totals['accepted']+=1
            else:
                totals['rejected']+=1
    totals.update(dict(cases=1,baseline=ordinary_size,forward=len(forward),reverse=len(back),
                       kept=len(best),gain=len(best)<ordinary_size,bits=len(bits),
                       framed_bytes=2+(len(bits)+7)//8,different=forward!=back))
    print(I,ordinary_size,len(forward),len(back),len(bits),flush=True)


if __name__=='__main__':
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    g={ids[x]:tuple(ids[y] for y in ps) for x,*ps in raw}
    assert len(g)==469
    stats,totals=Counter(),Counter()
    for I in list(row for row in g.values() if len(row)==2)[3:4]:
        if len(I)==2:
            test(g,I,stats,totals)
    assert totals['baseline']==3338
    print(dict(stats),dict(totals))
