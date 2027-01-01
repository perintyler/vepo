from collections import Counter,defaultdict
from itertools import product,combinations
from random import Random
from functools import lru_cache
from consensus import consensus,Conflict,common_payload
from refine import normal,refine,Transport,join,meet
rng=Random(913)
w=Counter()
@lru_cache(None)
def edge(a,b,d):
    return (join if d else meet)(a,b) is not None
def test(plans):
    w['families']+=1
    for d in (0,1):
        target=all(edge(a,b,d) for a,b in combinations(plans,2))
        ctr=Counter()
        v=consensus(plans,upper=d,work=ctr)
        assert ctr['bounds']<=2*len(plans)-2
        assert target==(not isinstance(v,Conflict)),(plans,d,v)
        w['bounds']+=ctr['bounds']
        if target:
            assert all(isinstance(t,Transport) for t in v.maps)
            w['upper' if d else 'lower']+=1
            assert consensus(plans[::-1],upper=d).schema==v.schema
        else:
            assert not edge(plans[v.left],plans[v.right],d)
S=[(1,)]+[(i,a,1-a) for i in range(2) for a in range(2)]
groups=defaultdict(set)
for j in range(5):
    for p in product(S,repeat=j):
        def size(s):return sum(g[0] if len(g)==1 else g[1+int(g[0] in s)] for g in p)
        groups[size(()),size((0,)),size((1,))].add(normal(p))
groups=[sorted(g,key=str) for g in groups.values() if len(g)>=3]
for g in groups:
    for plans in combinations(g,3):test(plans)
assert w['families']<=200000
print(len(groups),w)
for _ in range(2500):
    g=rng.choice(groups)
    test(tuple(rng.choices(g,k=rng.randint(3,8))))
print(w)
from itertools import combinations
E=list(combinations(range(4),2))
G=Counter()
for mask in range(64):
    forbidden=[e for i,e in enumerate(E) if mask>>i&1]
    for higher in (0,1):
        def schema(i):
            p=[]
            for j,(u,v) in enumerate(forbidden):
                if higher:
                    p.append((0,1,1) if i==u else (1,1,1) if i==v else (1,))
                else:
                    p.extend([(1,),(j,1,0)] if i==u else [(j,1,0),(1,)] if i==v else [(j,2,1)])
            return tuple(p)
        for k in range(1,5):
            for ids in combinations(range(4),k):
                v=consensus([schema(i) for i in ids],upper=higher)
                conflict=any(u in ids and t in ids for u,t in forbidden)
                assert conflict==isinstance(v,Conflict),(mask,higher,ids,v)
                G[higher,conflict]+=1
print(G)
