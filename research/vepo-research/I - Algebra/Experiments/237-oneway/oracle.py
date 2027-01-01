from itertools import product,permutations
from oneway import solve
from consider import insert
from progress import _bits
from rechain import chain
def orders(n):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        yield d,[s for s in permutations(range(n)) if all(s.index(i)<=s.index(j) for j in s for i in _bits(d[j]))]
cases=pairs=solved=0
for n,m in product(range(1,4),repeat=2):
    t=[0]*n+[1]*m
    for (a,aa),(b,bb) in product(orders(n),orders(m)):
        for cells in product(range(1<<n),repeat=m):
            d=insert(a+tuple(x<<n for x in b),[(i,j+n) for j,c in enumerate(cells) for i in _bits(c)])
            z=solve(d,t)
            assert z.producer in aa and tuple(j-n for j in z.consumer) in bb
            r=chain(d,t,z.producer+z.consumer)
            assert set(r.foreign)==set(z.records)
            opt=n+m
            for x,y in product(aa,bb):
                high=-1
                value=0
                for j in y:
                    rank=max((x.index(i) for i in _bits(cells[j])),default=-1)
                    if rank>high:
                        high=rank
                        value+=1
                opt=min(opt,value)
                pairs+=1
            assert opt==r.price and pairs<=1000000
            cases+=1
            solved+=opt
    print(n,m,cases,pairs,solved,flush=True)
