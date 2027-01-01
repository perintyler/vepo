from precision161 import *
from workload_orders import solve,select
from atomic_groups import Groups
from fractions import Fraction
for k in range(1,5):
    groups=Groups(list(range(2*k+1)),[])
    for power in (False,True):
        rows=[]
        for side in (0,1,0):
            edges=[1<<(side*k+i)|1<<(2*k) for i in range(k) for _ in range((1<<i) if power else 1)]
            rows.append((edges,edges))
        plan,work=solve(groups,rows)
        expected=sum(gcd(x,y)==1 for x in range(1,1<<k,2) for y in range(1,1<<k,2)) if power else (sum(gcd(x,y)==1 for x in range(1,k+1,2) for y in range(1,k+1,2)) if k%2 else 1)
        assert len(plan['menu'])==expected
        for i in range(81):
            v=Fraction(*select(plan,[i,80-i,0])['peak'])
            if power:assert 80*v==witness(k,i,80-i,Work())
        print(k,power,len(plan['paths']),expected,work['work']['samples'])
for k in [6,7,8]:
    M=(1<<k)-1
    w=Work()
    for A in range(81):
        B=80-A
        peak=witness(k,A,B,w)
        w.charge('signed',1<<(2*k))
        assert 2*peak==80*M+min(abs(A*x+B*y) for x in range(-M,M+1,2) for y in range(-M,M+1,2))
    print(k,w['signed'])
