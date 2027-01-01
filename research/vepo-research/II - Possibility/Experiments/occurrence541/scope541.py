from repair540 import *
from attached_rules import TRUE,forest
from pin537 import fixed

def intervals(L):
    schedule={8:[(1873,),(-1873,961),(-1873,-961)],11:[(2167,1884),(2167,-1884),(-2167,)],13:[(2167,),(-2167,)]}
    for j,(_,pinned,C,o) in enumerate(L):
        for p in schedule.get(j,[()]):
            P,R,o2=fixed(C,o,p,Work()) if p else (set(),C,o)
            yield j,p,set(pinned)|P,R,o2

def terms(a):
    occ,parents=forest(a.atlas)
    gates={r:j for j,r in a.gates.items()}
    def either(lits):
        s=set(lits)-{-TRUE}
        if not s:return -TRUE
        if TRUE in s or any(-i in s for i in s):return TRUE
        if len(s)==1:return next(iter(s))
        return gates[tuple(sorted(s))]
    @cache
    def reach(p):
        if root(p):return TRUE
        E=defaultdict(list)
        for parent,g in parents[p]:E[parent].append(g or TRUE)
        assert E
        return either(-either((-reach(parent),-either(L))) for parent,L in E.items())
    for p,s in zip(a.atlas.paths,a.atlas.streams):
        if not src(p):continue
        r=reach(p)
        for t,(g,b) in enumerate(s):
            if not b:continue
            i=(1 if g>0 else -1)*a.atlas.rep[abs(g)] if g else TRUE
            yield p,t,r,i,len(b)

def scopes(T):
    return {tuple(sorted([abs(r),abs(i)])) for p,t,r,i,b in T if TRUE not in (abs(i),abs(r)) and abs(i)!=abs(r)}

def zero(cases,C):
    cert={}
    for c in C:
        if len(c)!=2:continue
        v=tuple(sorted(map(abs,c)))
        if v in cases:cert[v]=tuple(-i for i in sorted(c,key=abs))
    return cert

def main():
    a=Attached(*map(read_snapshot,REFS))
    N,M,L=load()
    T=list(terms(a))
    S=scopes(T)
    Z=zero(S,a.clauses)
    Q=S-Z.keys()
    print('terms',len(T),sum(t[-1] for t in T),'pairs',len(S),'binary',len(Z),'remaining',len(Q))
    print('sample',sorted(Q)[:8])
    for j,p,P,R,o in intervals(L):
        rank={i:k for k,i in enumerate(o)}
        B,_=tree(R,o,Work())
        K={v for v in Q if all(i in rank for i in v)}
        missing=[v for v in sorted(K) if max(map(rank.get,v)) not in B[min(map(rank.get,v))]]
        print('part',j,p,len(K),len(missing),missing[:4])
    print('terms_json',json.dumps(T))
    print('cert_json',json.dumps(sorted(Z.values())))
if __name__=='__main__':main()
