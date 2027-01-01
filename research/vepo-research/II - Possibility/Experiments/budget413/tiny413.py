from curve413 import *
from itertools import product
r=Random(413)
total=0
for _ in range(75):
    a,b,c=[defaultdict(set),defaultdict(set),defaultdict(Counter)]
    for k in (1,2,3):
        pool=list(map(bytes,product(b'ab',repeat=k)))
        for d in (a,b):
            d[k].update(r.sample(pool,r.randint(0,min(2,len(pool)))))
        c[k].update({s:r.randint(1,4) for s in r.sample(pool,r.randint(0,len(pool)))})
    curves,L,T=joint(a,b,c)
    v=[None]*len(curves[0])
    for q in masks(sum(t.opt<<off for k,t,old,off in T)):
        z=sum(t.replay(old^(t.opt&(q>>off)),c[k]) for k,t,old,off in T)
        j=q.bit_count()
        v[j]=merge(v[j],point(z,q))
        total+=1
    assert curves[0]==v
print("passed",total)
