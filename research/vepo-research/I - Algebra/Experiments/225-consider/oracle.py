from consider import Maximal
from itertools import permutations,product
from random import Random
from progress import _bits
rng=Random(225)
cases=comparisons=calls=0
for n in (3,4):
    paths=list(permutations(range(n)))
    languages={}
    for cells in product(range(3),repeat=n*(n-1)//2):
        ds=[1<<i for i in range(n)]
        it=iter(cells)
        for j in range(n):
            for i in range(j):
                v=next(it)
                if v==1:ds[j]|=1<<i
                if v==2:ds[i]|=1<<j
        if any(ds[i]&~ds[j] for j in range(n) for i in _bits(ds[j])):continue
        mask=0
        for k,seq in enumerate(paths):
            x=0
            for i in seq:
                x|=1<<i
                if ds[i]&~x:break
            else:mask|=1<<k
        languages[mask]=tuple(ds)
    for allowed in (range(64) if n==3 else [rng.getrandbits(24) for _ in range(100)]+[(1<<24)-1]):
        contained=[q for q in languages if not q&~allowed]
        expected=set()
        for a in contained:
            comparisons+=len(contained)
            if not any(a!=b and not a&~b for b in contained):expected.add(languages[a])
        z=Maximal([languages[1<<k] for k in _bits(allowed)])
        assert set(z.orders)==expected
        calls+=z.nodes
        cases+=1
    print(n,cases,comparisons,calls,flush=True)
