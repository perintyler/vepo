from merge334 import *
from random import Random
rng=Random(334);n=0
for j in range(150):
    V={1425}|set(range(1,3+j%5))
    C=[]
    L={v:{rng.randint(1,6)}for v in sorted(V)}
    for _ in range(j%11):
        G=rng.sample(sorted(V),rng.randint(2,len(V)))
        a=rng.randint(1,len(G)-1)
        C.append(tuple([-x for x in G[:a]]+G[a:]))
    templates={}
    for b in (0,1,-1):
        rules=rules334(C,b)
        P=policy(V,rules,L,8,Work())[0][::-1]
        templates[b]=attempt(P,V,L,rules)[0]
    def valid(S):return all(any((abs(i)in S)==(i>0)for i in c)for c in C)
    for m in range(1<<len(V)):
        X={i for t,i in enumerate(sorted(V))if (m>>t)&1}
        if not valid(X):continue
        S=set()
        for D in templates[int(1425 in X)]:
            S|=D&X
            assert valid(S)
        assert S==X
        for D in reversed(templates[-1]):
            S|=D-X
            assert valid(S)
        assert S==V
        n+=1
print('targets',n)
