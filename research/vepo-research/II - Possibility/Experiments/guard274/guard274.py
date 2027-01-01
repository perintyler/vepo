from fixed273 import *
def build(Q,T,w):
    H=incidence(T)
    Z={ij:{ab:sum(1<<j for j,row in enumerate(H)if m>>row[0]&1)for ab,m in t.items()}for ij,t in T.items()}
    I=list(residual(Q))
    V=[]
    R=[]
    assert prod(m.bit_count()for m in Q)<=4096
    for x in product(*(list(indices(m))for m in Q)):
        w.charge("vertex",len(T))
        if not active(x,T,0):continue
        V.append(tuple(x[i]for i in I))
        R.append(union(t.get((x[i],x[j]),0)for (i,j),t in Z.items()))
    assert 0 in R and len(set(V))==len(V)
    return V,R,list(map(len,H))

def neighbors(V,w):
    d=len(V[0])
    E=[0]*len(V)
    for p in range(d):
        g=defaultdict(int)
        for i,v in enumerate(V):
            w.charge("make",d)
            k=v[:p]+v[p+1:]
            g[k]|=1<<i
        for i,v in enumerate(V):E[i]|=g[v[:p]+v[p+1:]]^(1<<i)
    return E

def reach(E,start,G,w):
    S=U=start&G
    while U:
        w.charge("flood",U.bit_count())
        U=union(E[i]for i in indices(U))&G&~S
        S|=U
    return S

def sinks(E,R,w,verify=False):
    by=defaultdict(int)
    for i,r in enumerate(R):by[r]|=1<<i
    roots=[]
    permanent=by[0]
    missed=0
    for r,X in sorted(by.items()):
        w.charge("select",len(by))
        allow=union(Y for q,Y in by.items()if not q&~r)
        if verify:
            M=X&~reach(E,permanent,allow,w)
            missed+=M.bit_count()
            if reach(E,permanent&-permanent,allow,w)==allow:assert not M
        while X:
            b=X&-X
            C=reach(E,b,X,w)
            if not any(E[i]&allow&~by[r]for i in indices(C)):roots.append(b.bit_length()-1)
            X^=C
    return roots,missed

if __name__=='__main__':
    for label,Q,T,w in original(sys.argv[1:]):
        V,R,H=build(Q,T,w)
        E=neighbors(V,w)
        roots,missed=sinks(E,R,w,True)
        print('summary',label,len(V),sum(m.bit_count()for m in E)//2,len(set(R)),R.count(0),missed,len(roots),Counter(R[i].bit_count()for i in roots))
        for i in roots[:10]:print(i,V[i],list(indices(R[i])))
        print('work',w)
