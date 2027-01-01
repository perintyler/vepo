from itertools import permutations
from math import factorial
ops=0
for n in range(1,5):
    safe=[]
    for p in permutations(range(2*n)):
        assert ops<45000
        ops+=1
        if any(p.index(i+1)<p.index(i) for i in range(0,2*n,2)):continue
        if any(p.index(i)<p.index(j)<p.index(i+1) for i in range(0,2*n,2) for j in range(0,2*n,2)):continue
        safe.append(p)
    assert len(safe)==factorial(n)
    S=set(safe)
    for p in safe:
        assert all(p[:i]+(p[i+1],p[i])+p[i+2:] not in S for i in range(2*n-1))
    print(n,len(S),ops)
