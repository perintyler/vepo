"""Pinned real DAG. Count parent reads vs certificate preparation separately."""
from collections import Counter
from itertools import islice
from ancestor_color import Oracle
from optimistic import optimistic,dominated,refute
from git_replay import TIP,git


def prefixes(g,inputs):
    ids=list(dict.fromkeys(inputs))
    known={v:() for v in ids}
    start,end=0,len(ids)
    root=False
    cursor=0
    while cursor<len(ids):
        if not root and len(ids)==cursor+1:
            break
        v=ids[cursor]
        known[v]=g[v]
        root|=not g[v]
        for p in g[v]:
            if p not in known:
                known[p]=()
                ids.append(p)
        cursor+=1
        pending=set(ids[cursor:])
        if cursor==end:
            if not root and len(pending)>1 and all(
                len(pending.intersection(g[t])) in (0,len(pending)) for t in ids[start:end]
            ):
                break
            start,end=end,len(ids)
        if cursor>=2 and cursor&(cursor-1)==0 and pending:
            yield cursor,known,pending
    yield cursor,known,None


def run(g,I,oracle,c):
    c['interfaces']+=1
    found=cheap=None
    before=oracle.work['LP']
    for cost,h,p in prefixes(g,I):
        if p is None:
            break
        if cheap is not None:
            continue
        c['checks']+=1
        c['check_vertices']+=len(h)
        c['check_edges']+=sum(len(row) for row in h.values())
        old,new=optimistic(h,p,I)
        if any(v in new for v in I):
            c['visible_refutation']+=1
            continue
        open_ids=[v for v,row in new.items() if not dominated(v,row,old)]
        if not open_ids:
            cheap=cost
        if found is None and not any(refute(oracle,old,v,new[v]) for v in open_ids):
            found=cost
    cheap=min(cheap or cost,cost)
    found=min(found or cost,cost)
    assert found<=cheap
    print(I,cost,cheap,found,oracle.work['LP']-before)
    c['baseline']+=cost
    c['dominance']+=cheap
    c['exact']+=found
    c['earlier']+=found<cost
    c['LP_gain']+=found<cheap


if __name__=='__main__':
    data=git('rev-list','--parents','--topo-order','--max-count=5001',TIP)
    raw=[row.split() for row in data.decode().splitlines()]
    labels={name:i for i,name in enumerate(sorted(row[0] for row in raw))}
    g={labels[x]:tuple(labels[y] for y in ps) for x,*ps in raw}
    assert len(g)==469
    cases=list(islice((row for row in g.values() if len(row)>1),30))
    cases+=[tuple(sorted(list(g)[:n])) for n in (4,16)]
    oracle=Oracle(1800)
    c=Counter()
    try:
        for row in cases:
            run(g,row,oracle,c)
    finally:
        oracle.close()
    print(dict(c),dict(oracle.work))
