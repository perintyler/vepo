from guard188 import *
rng=Random(18801)
overall=Counter()
for _ in range(128):
    n=rng.randint(1,6)
    a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.22])
    states=[m for m in range(1<<n) if all(not a.pred[b]&~m for b in bits(m))]
    q=rng.randint(1,6)
    def make():
        f,h,k=rng.choices(list(a.pred),k=3)
        return {m:(bool(m&f),bool(m&(h if m&f else k))) for m in states}
    queries=[make() for _ in range(q)]
    def stable(B):
        labels={m:tuple(queries[j][m] for j in range(q) if B>>j&1) for m in states}
        sig={}
        for m in states:
            key=labels[m]
            out=tuple((labels[m|b|a.pred[b]],labels[m&~(b|a.succ[b])]) for b in a.pred)
            if sig.setdefault(key,out)!=out:return False
        return True
    ok=[stable(B) for B in range(1<<q)]
    true=[S for S in range(1<<q) if all(ok[S|B] for B in range(1<<q))]
    terms=[]
    for b in a.pred:
        edges=[sum(1<<j for j,Q in enumerate(queries) if Q[m]!=Q[m^b]) for m in states if m&b and not m&a.succ[b]]
        if len(set(edges))>1:terms.extend(edges)
    assert true==[S for S in range(1<<q) if all(S&t for t in terms)]
    if true:
        best=min(map(int.bit_count,true))
        opts=[s for s in true if s.bit_count()==best]
        assert hit(terms,Work())==(best,len(opts),min(opts))
    else:overall["impossible"]+=1
    overall.update(states=len(states),batches=1<<q,pairs=4**q)
print(dict(overall))
