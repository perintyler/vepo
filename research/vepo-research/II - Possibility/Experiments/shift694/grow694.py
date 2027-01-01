from shift694 import *
def expand(p,doc,x,cands,U,caller):
    V=set(doc['coordinates'])
    S=set(doc['retained'])
    protected=V|U|set().union(*(scope(r) for r in p.obs.values() if scope(r)&U))
    if caller:protected.update(*(scope(q) for q in p.callers.values()))
    available=x.keys()-protected
    at=defaultdict(list)
    for m,G in [(set(),p.base)]+[(m,p.final) for c,d,m in p.records]:
        y=toggle(x,m)
        for q in G:
            if TRUE in q or any(-t in q for t in q):continue
            edge={abs(t) for t in q if holds(y,t)}
            if not m:edge-=U
            assert edge
            if edge<=available:
                for i in edge:at[i].append(edge)
    read=defaultdict(list)
    for j,q in p.obs.items():
        z=scope(q)
        if z&V:continue
        for i in z&available:
            if truth(x,{i},q):read[i].append((j,z-{i}))
    R={}
    frozen=set()
    for i in sorted(read,key=lambda k:(len(at[k]),k)):
        if i in frozen or any(e-{i}<=R.keys() for e in at[i]):continue
        for j,others in read[i]:
            if others.isdisjoint(R):
                R[i]=j
                frozen.update(others)
                break
    print("grow",caller,len(R))
    return R
def prove(p,doc,x,cands,U,R):
    V=set(doc['coordinates'])
    S=set(doc['retained'])
    tags=set().union(*(cands[i] for i in U))
    assert all(scope(p.obs[j])<=V for j in S) and S.isdisjoint(tags)
    assert not {p.chunks[j][0] for j in tags}&{p.chunks[j][0] for j in S}
    assert U.isdisjoint(V|R.keys()) and V.isdisjoint(R)
    free=U|R.keys()
    assert whole(x,free,p.base)
    for i,j in R.items():
        assert {abs(t) for t in truth(x,free,p.obs[j])}=={i}
    varying=set()
    for j,r in p.obs.items():
        form=truth(x,free,r)
        if form:varying.add(j)
        if scope(r)&U and form:
            assert len(form)==1 and j in cands[abs(next(iter(form)))]
    for i in U:
        assert cands[i] and not cands[i]&p.callers.keys()
        for j in cands[i]:
            assert {abs(t) for t in truth(x,free,p.obs[j])}=={i}
    for c,d,m in p.records:
        assert m<=V
        y=toggle(x,m)
        assert whole(y,set(R),p.final)
        for j,q in p.obs.items():
            a,b=truth(x,set(R),q),truth(y,set(R),q)
            if j in d:assert not a and not b and a!=b
            else:assert a==b
    w=Work()
    post=p.final|signed({j:q for j,q in p.callers.items() if j not in varying},p.active)
    f,res=simplify_units(sorted(post),w)
    f.add(TRUE)
    fixed={i for i in U if (i if x[i] else -i) in f}
    charged={j for j in tags if (f.issuperset(p.obs[j]) if j in p.active else any(-t in f for t in p.obs[j]))}
    K={j:q for j,q in p.obs.items() if j not in varying}
    G=p.base|signed(K,p.active)
    old=set()
    for i in sorted(U):
        E=G|signed({j:p.obs[j] for j in cands[i]},p.active^cands[i])
        pins,res=simplify_units(sorted(E),w)
        if (-i if x[i] else i) in pins:old.add(i)
    print("proof",len(R),len(varying),len(varying&p.callers.keys()),sorted(U-fixed),sorted(tags-charged),sorted(U-old),dict(w))
    return U&fixed&old&{i for i in U if cands[i]<=charged}
def setup():
    p,doc=instance()
    x,cands=find(p,doc)
    U=select(p,x,cands)
    return p,doc,x,cands,U
if __name__=='__main__':
    args=setup()
    for keep in [True,False]:
        R=expand(*args,keep)
        prove(*args,R)
