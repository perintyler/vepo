from temporal286 import *
from random import Random
rng=Random(286)
w=Work()
for _ in range(90):
    n=rng.randint(2,5)
    path={v:rng.randrange(3)for v in range(1,n+1)}
    clauses=[]
    for j in range(rng.randrange(10)):
        c=rng.sample(list(path),rng.randint(2,min(3,n)))
        c[0]*=-1
        if len(c)>2:c[2]*=rng.choice([-1,1])
        clauses.append(c)
    _,k,T=schedule(path,clauses,w)
    verify(path,clauses,T,w)
    def exact():
        for row in product(range(n),repeat=n):
            time=dict(zip(path,row))
            if all(any(time[b]<=time[-a]for a in c for b in c if a<0<b)for c in clauses):
                yield max(len({path[i]for i in path if time[i]==t})for t in set(row))
    assert k==min(exact())
print(90,w)
V=range(1,6)
legal=[0,1,3,7,6,14,30,31]
assert all((x^y).bit_count()==1 for x,y in zip(legal,legal[1:]))
C=[[-i if m>>(i-1)&1 else i for i in V]for m in range(32)if m not in legal]
print("nonmonotone",schedule({i:i for i in V},C,w)[:2],w)
