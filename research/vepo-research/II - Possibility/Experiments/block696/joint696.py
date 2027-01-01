from gate696 import *
from multi695 import selected,costs,prove,predict
def certify(p,doc,x):
    S=set(doc['retained'])
    V=set(doc['coordinates'])
    forbidden={p.chunks[j][0] for j in S}
    options=costs(p,x,V,forbidden)
    U=selected()-{290}
    cand,E,R=prove(p,doc,x,U,options)
    D=set().union(*cand.values())
    J=set().union(*(options[i][1] for i in U))
    Z={j for j,r in p.obs.items() if scope(r) and scope(r)<=L-P and p.chunks[j][0] not in forbidden}
    paths={p.chunks[j][0] for j in Z}
    assert paths.isdisjoint({p.chunks[j][0] for j in J|D})
    assert not L&(V|E|set().union(*(scope(p.obs[j]) for j in J)))
    assert not (A|P)&set().union(*(scope(q) for q in p.callers.values()))
    extra={i for i in set(R)-L if not any(i in scope(q) and scope(q)&(A|H|P) for q in p.obs.values())}
    # Keep a free passive bit only when no crossing hard edge loses its witness.
    rows=[(x,p.base,E|P|A)]
    for B in subsets(A):
        for m in [B,H]:
            for c,d,mask in p.records:rows.append((toggle(x,B^m^mask),p.final,P))
    w=Work()
    for y,F,free in rows:
        w.charge("filter",sum(map(len,F)))
        for q in sorted(F):
            if TRUE in q or any(-t in q for t in q):continue
            edge={abs(t) for t in q if holds(y,t)}-free
            assert edge
            if edge<=extra:extra.remove(min(edge))
    free=extra|E|A|P
    assert whole(x,free,p.base)
    for i in extra:
        assert {abs(t) for t in truth(x,free,p.obs[R[i]])}=={i}
    for i in E:
        affected={j for j,q in p.obs.items() if i in scope(q) and truth(x,free,q)}
        assert affected==cand[i]
        for j in affected:assert {abs(t) for t in truth(x,free,p.obs[j])}=={i}
    assert all({abs(t) for t in truth(x,free,p.obs[i+39])}=={i} for i in A|P)
    assert all(not truth(x,free,p.obs[j]) for j in S|J)
    for block in subsets(A):
        z=toggle(x,block)
        for m in [block,H]:
            response={i+39 for i in block}|({331,343} if m==H else set())
            for c,d,mask in p.records:
                y=toggle(z,m|mask)
                assert whole(y,extra|P,p.final)
                for j,q in p.obs.items():
                    w.charge('check',len(q))
                    old,new=truth(z,extra|P,q),truth(y,extra|P,q)
                    if j-39 in P and m==H:assert old and new is None
                    elif j in d|response:assert old!=new and not old and not new
                    else:assert old==new
    print('combine',len(E),len(extra),len(free),len(paths),dict(w))
    return cand,E,extra
if __name__=='__main__':
    p,doc=instance()
    x=p.witness(p.anchor)
    check(p,doc,x)
    certify(p,doc,x)
