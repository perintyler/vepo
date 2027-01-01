from cuts281 import *
from random import Random
rng=Random(281)
w=Work()
for trial in range(200):
    n=rng.randint(2,6)
    V=set(range(n))
    E={(i,j):rng.randrange(5)for i,j in product(V,repeat=2)if i!=j and rng.randrange(2)}
    for s,t in E:
        v,B=cut(V,E,s,t,5,w)
        assert v==min([5]+[sum(c or 5 for (a,b),c in E.items()if m>>a&1 and not m>>b&1)for m in range(1<<n)if m>>s&1 and not m>>t&1])
print(200,w)
V=set(range(16))
for E in [{(i,(i+1)%16):1 for i in V},{(i,j):1 for i,j in product(V,repeat=2)if i!=j}]:
    print(Counter(cut(V,E,*e,6,w)[0]for e in E))
