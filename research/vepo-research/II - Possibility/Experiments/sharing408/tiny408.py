from pools408 import *
from itertools import combinations, permutations
D=(b'000',)
g=[]
for s in (b'110',b'101',b'011'):
    c=Counter([s,b'110',b'101',b'011'])
    g.append((0,c,5))
for n in (1,2,3):
    for a in combinations(g,n):
        z=min(sum(w*next(i for i,b in enumerate(p,1) if s[b]!=48) for _,c,_ in a for s,w in c.items()) for p in permutations(range(3)))
        assert z==5*n+int(n==3) and z-5*n==gap(D,a,Counter())
        print(n,z)
