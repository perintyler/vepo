from grow332 import *
_,_,_,V,C,L=data()
p,rest=policy(V,sides(C,False),L,9,Work())
assert not rest
for i,D in enumerate(reversed(p)):
    if files(D,L)>8:
        print(i,len(D),sorted((x,L[x])for x in D)[:50])
        t={x:j for j,r in enumerate(reversed(p))for x in r}
        ties=[(sorted(A&D),sorted(B&D))for A,B in sides(C,False) if max(map(t.get,A))==max(map(t.get,B))==i]
        print(len(ties),ties[:40])
