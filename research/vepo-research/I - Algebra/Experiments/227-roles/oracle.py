from controlset import minimum,impose
from consider import contains
from itertools import permutations, product,combinations
from progress import _bits
def orders(n):
    for cells in product(range(3),repeat=n*(n-1)//2):
        ds=[1<<i for i in range(n)]
        it=iter(cells)
        for j in range(n):
            for i in range(j):
                v=next(it)
                if v==1:ds[j]|=1<<i
                if v==2:ds[i]|=1<<j
        if any(ds[i]&~ds[j] for j in range(n) for i in _bits(ds[j])):continue
        paths=[]
        for seq in permutations(range(n)):
            x=0
            for i in seq:
                x|=1<<i
                if ds[i]&~x:break
            else:paths.append(seq)
        yield ds,set(paths)
from roles import design
from consider import insert
def score(base,q):
    endpoints=set()
    for j,mask in enumerate(q):
        for i in _bits(mask&~base[j]):
            if not any(z!=j and z!=i and q[z]>>i&1 for z in _bits(mask)):
                endpoints.update((i,j))
    return len(endpoints),sum((a^b).bit_count() for a,b in zip(base,q))
cases=probes=calls=0
for n in range(1,5):
    family=list(orders(n))
    for base,paths in family:
        for target,ok in family:
            if not ok<=paths:continue
            probes+=len(family)
            assert probes<=1000000
            expected=min(score(base,q) for q,ext in family if ext<=ok)
            z,v,exact=design(base,[target])
            assert exact and expected==(z.support,z.added)
            assert insert(tuple(base),z.edges)==z.order
            assert contains(z.order,target)
            cases+=1
            calls+=v
print(cases,probes,calls)
