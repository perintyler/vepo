from pilot559 import *
from itertools import product
def shrink(p,r,z,c,d,G,cap,w):
    refs=defaultdict(set)
    for k,g in enumerate(G):
        for i in g:refs[i].add(k)
    free=set()
    seen=set()
    for i in refs:
        if i in seen:continue
        L={i}
        J=set()
        for j in range(len(refs)):
            J={h for i in L for h in refs[i]}
            Z={u for h in J for u in G[h]}
            if L==Z:break
            L=Z
        seen.update(L)
        assert len(L)<18
        best=0
        w.charge("states",1<<len(L),400000)
        for vals in product((False,True),repeat=len(L)):
            flips={u for u,t in zip(L,vals) if t}
            if not all(any((c[u]<0)^(u in flips) for u in G[h]) for h in J):continue
            v=sum(c[u] for u in flips)
            assert v>=0
            if v<=cap:free.update(flips)
    free.update(i for i,v in enumerate(c) if i not in seen and v<=cap)
    C=p.clauses.copy()
    for i,(_,_,u,g,b,v) in enumerate(p.chunks):
        if i not in free:C.extend(soft(u,g,r.target[i]^bool(z>>i&1)))
    pins,R=simplify_units(C,w)
    fixed={abs(i):i>0 for i in pins}
    V=(p.a.source|p.a.gates.keys())-fixed.keys()
    print('reduced',len(free),len(V),len(R),'neg',sum(d[i]<0 for i in free),'size',sum(min(d[i],0) for i in free))
    return free,fixed,V,R

def split(p,V,R):
    adj={i:{i} for i in V}
    for row in R+[r[2:4] for r in p.chunks]:
        L=set(map(abs,row))&V
        for i in L:adj[i].update(L)
    V=set(V)
    while V:
        Q=[min(V)]
        V.remove(Q[0])
        for k in Q:
            for j in sorted(adj[k]&V):
                Q.append(j);V.remove(j)
        yield Q

def prep():
    p,r,z,N,dual,c,d=init()
    a,y=pilot(p,r,z,c,d,N)
    cap=sum(c[j] for j in bits(y^z))
    assert all(satisfies(C,a) for C in p.clauses)
    assert sum(d[j] for j in bits(y^z))==820
    G=groups(p,r,z,c,N)
    assert all(i in set(u for g in G for u in g) for i,v in enumerate(c) if v<0)
    w=Work()
    free,fixed,V,R=shrink(p,r,z,c,d,G,cap,w)
    B=list(split(p,V,R))
    print('blocks',Counter(map(len,B)),dict(w))
    for Q in sorted(B,key=len,reverse=True)[:3]:
        print('big',Q[:25],sum(1 for clause in R if abs(clause[0]) in Q))
    return p,r,z,N,dual,c,d,cap,free,fixed,V,R,B

if __name__=='__main__':prep()
