from itertools import combinations
from collections import Counter
from owners import Owners
C=Counter()
for m in range(1,4):
    for mask in range(1<<(1<<m)):
        sets=[i for i in range(1<<m) if mask>>i&1]
        J=len(sets)
        L=J+1
        for k in range(1,J):
            want=any(all(any(v>>c&1 for v in take) for c in range(m)) for take in combinations(sets,k))
            r=[];o=[];s=[]
            prev=[0]*J
            fail=0
            for c in range(1,m+2):
                counts=[L*c+(v>>(c-1)&1) for v in sets]
                for j,(p,q) in enumerate(zip(prev,counts)):
                    r.extend([c]*(q-p));o.extend([j]*(q-p));s.extend([None]*(q-p))
                prev=counts
                needed=k*L*c+(c<=m)
                new=sum(counts)-needed
                assert new>=fail
                r.extend([c]*(new-fail));o.extend([0]*(new-fail));s.extend([False]*(new-fail))
                fail=new
            a=Owners(r,[(j,) for j in range(len(r))],o,s)
            p=a.plan()
            assert len(p)==k*L*(m+1)
            assert (len({o[i] for i in p})<=k)==want
            C.update(cases=1,yes=want,tests=len(r))
print(C)
