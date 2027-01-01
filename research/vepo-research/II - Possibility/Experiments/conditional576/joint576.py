from test576 import *
from math import prod
def extra():
    path=Path(__file__).parent/'test.log'
    assert sha256(path.read_bytes()).hexdigest()=='cba1cb6c5843fc7e71a8a94d482a2e2010ba8381a89ad2552f722053d416d995'
    return [(frozenset(B),z,m) for B,z,m in json.loads(path.read_text().split('json ')[1])]
def joint(p,C,J,x,y,u,v,U):
    Q=cores()
    bags=linked(Q)
    T,W,base=price(p)
    w=Work()
    alternatives=extra()
    const=[]
    scopes=[]
    for L,D,F in bags:
        if not D:const.extend(P for A,P in L)
        else:
            i,=[i for i,(H,t) in enumerate(U) if D<=H]
            scopes.append((i,L))
    assert hit([P for D,P in Q if not D],W,w)[0]==u-base
    owners={}
    sets=[]
    for i,(H,tab) in enumerate(U):
        rel=[(D,P) for k,L in scopes if i==k for D,P in L]
        offset=hit([P for D,P in rel if not D],W,w)[0]
        for S,(d,m) in tab.items():
            target=hit([P for D,P in rel if D<=S],W,w)[0]-offset
            if target<d and i==0:
                d,m=min((z+base-u,l) for A,z,l in alternatives if S<=A)
            assert d==target
            a={j:b^(m>>j&1==1) for j,b in x.items()}
            assert cost(p,a)==u+d and all(satisfies(c,a) for c in C)
            live=labels(p.chunks,a)
            assert all(live[j] for j in S)
            assert m==sum(1<<j for j in a if a[j]!=x[j])
            tab[S]=d,m
            for j in a:
                if x[j]!=a[j]:assert owners.setdefault(j,i)==i
        sets.append({m for d,m in tab.values()})
        print('scope',i,len(rel),len(sets[-1]),len(set(d for d,m in tab.values())))
    assert len(set.union(*(set(H) for H,t in U)))==sum(len(H) for H,t in U)
    common=set(J)-set.union(*(set(H) for H,t in U))
    assert len(common)==33
    fixed={j if x[j] else -j for j in x if j not in owners}|{TRUE}
    for j in J:
        for t in p.chunks[j][2:4]:
            if t not in fixed:assert j in U[owners[abs(t)]][0]
    for c in C:
        if not fixed.isdisjoint(c):continue
        assert any(all(any(owners.get(abs(t))==i and (x[abs(t)]^(m>>abs(t)&1==1))==(t>0) for t in c) for m in sets[i]) for i in range(len(U))),c
    for _,_,r,g,b,t in p.chunks:
        if 2*t!=p.a.total and -r not in fixed and -g not in fixed:
            assert len({owners[abs(q)] for q in (r,g) if q not in fixed})<=1
    print('verified',len(Q),len(bags),len(scopes),len(owners),prod(map(len,sets)),len(common),dict(w))
    print('json',json.dumps([[[sorted(S),d,m] for S,(d,m) in tab.items()] for H,tab in U]))
if __name__=='__main__':
    args=endpoints()
    joint(*args,upper(*args))
