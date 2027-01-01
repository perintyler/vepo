from itertools import permutations,product
from inevitable import find,verify
from independent import verify as other
from flexible import layers
from progress import _bits
from consider import generators
cases=checks=0
for n in range(2,6):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        for a in range(1,2**n-1):
            if any(d[i]&~a for i in _bits(a)):continue
            edges=[(i,j) for i,j in generators(d) if a>>i&1 and not a>>j&1]
            for h in range(len(layers(d,())),n+1):
                z=find(d,a,h)
                if z.pairs:assert other(d,a,h,z.pairs) and verify(d,a,h,z.pairs)
                opt=0
                for k in range(1,min(a.bit_count(),n-a.bit_count())+1):
                    for path in permutations(edges,k):
                        allowed=other(d,a,h,path)
                        assert allowed==verify(d,a,h,path)
                        if allowed:opt=max(k,opt)
                        checks+=1
                assert len(z.pairs)==opt and checks<=1000000
                cases+=1
    print(n,cases,checks,flush=True)
for n in (2,4,8,16,32):
    d=tuple(1<<i for i in range(n))+tuple((1<<i)|(1<<(i+n)) for i in range(n))
    assert len(find(d,(1<<n)-1,3).pairs)==1
