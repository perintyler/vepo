from grow694 import *
def predict(p,J,n):
    paths={p.chunks[j][0] for j in J}
    size=sum(p.chunks[j][2] for j in J)
    return {((h+len(paths),b+size,c+n),d^J) for (h,b,c),d in p.effects}
def audit(p,x,cands,U,R):
    rng=Random(694)
    A=sorted(U)
    P=sorted(R)
    w=Work()
    for k in range(16):
        I=set() if k==0 else U if k<3 else set(rng.sample(A,k-2))
        T=set() if k==1 else set(P) if k<=2 else {i for i in P if rng.randrange(2)}
        z=toggle(x,I|T)
        J=frozenset().union(*(cands[i] for i in I))
        goal=predict(p,J,len(I))
        direct=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        assert set(direct.effects())==goal
        for key,n in direct.work.items():w.charge(key,n)
        print('test',k,len(I),len(T),min(c for c,d in goal),direct.work['states'])
    print('audit',dict(w))
def opts(p,doc,x,cands,U):
    R=better(p,doc,x,cands,U,False)
    print('near',[(i,x[i],R.get(i)) for i in (3,4,5)],p.obs[3])
    for i in [4,5]:
        if i in R:
            y=toggle(x,{i,3})
            if valid(y,p.base):
                direct=ImageFront(y,p.base,p.final,p.callers,p.chunks)
                result=set(direct.effects())
                print("negative",i,result==predict(p,frozenset(cands[3]),1),len(result),sorted(c for c,d in result)[:4])
    print('lost',sorted(U-prove(p,doc,x,cands,U,R)))
    for i in [4,5]:
        R.pop(i,None)
        if prove(p,doc,x,cands,U,R)==U:break
    assert prove(p,doc,x,cands,U,R)==U
    print('free',len(R),sorted(R))
    audit(p,x,cands,U,R)
def better(p,doc,x,cands,U,caller):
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
        if z&set().union(*(m for c,d,m in p.records)):continue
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

if __name__=='__main__':opts(*setup())
