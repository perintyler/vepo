from move703 import *
import core706 as core

def trial(x,B,F,D,K):
    ix=core.Solver(x,B,F,D,K)
    w=Work()
    try:ans=core.all_effects(ix.root,w)
    except OverflowError as exc:return ["unknown",str(exc),dict(ix.work),dict(w)]
    rng=Random(706)
    direct=Work()
    q=Work()
    def verify(K2,paid):
        solve=Lower(x,B,F,D,K2,set(),paid)
        got=core.ask(ans,K2,paid,q)
        assert solve.effects().keys()==got
        merge(direct,solve.work)
        return len(got)
    counts=[verify(K,set())]
    paths=sorted({p for p,q,n in K})
    for i in range(4):
        K2=[(p,t,rng.randint(1,1000)) for p,t,n in K]
        paid={p for p in paths if rng.randrange(2)}
        counts.append(verify(K2,paid))
    for m,f in sorted(ans)[:8]:
        K2=[(p,t,1 if m>>j&1 else m.bit_count()+1) for j,(p,t,n) in enumerate(K)]
        verify(K2,set())
        assert any(d==frozenset(core.ids(m)) for c,d in core.ask(ans,K2,set(),q))
    minimal=sum(not any(n!=m and not n&~m for n,g in ans) for m,f in ans)
    return [len(ans),minimal,counts,dict(ix.work),dict(w),dict(q),dict(direct)]
if __name__=='__main__':
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():
        print("case",json.dumps([p,j,*trial(x,B,B|T,D,ks[p])]))
