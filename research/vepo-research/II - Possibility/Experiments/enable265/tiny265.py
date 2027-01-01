from frontier265 import *
from random import Random
rng=Random(265)
calls=0
cases=0
for n in range(1,6):
    domain=list(product(range(3),repeat=n))
    for f in range(20):
        seeds=rng.sample(domain,rng.randrange(min(12,len(domain))+1))
        true={x for x in domain if any(le(y,x)for y in seeds)}
        false=set(domain)-true
        w=Work()
        P,N=frontier(n,lambda x:x in true,w)
        assert P==sorted(x for x in true if not any(le(y,x)for y in true if x!=y))
        assert N==sorted(y for y in false if not any(le(y,x)for x in false if x!=y))
        cases+=1;calls+=w['calls']
print(cases,calls)
n=4
w=Work()
p,q=frontier(n,lambda x:sum(x)>=n,w)
print(len(p),len(q),w)
