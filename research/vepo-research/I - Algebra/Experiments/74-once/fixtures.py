from once import compile_once
from itertools import product
from collections import Counter
S=[(i,x,y) for i in range(3) for w in ('a','b') for x,y in [(w,''),('',w)]]
seen=set()
for k in range(5):
    for p in product(S,repeat=k):
        c=compile_once(p,2)
        if c.reason not in seen:
            print(c.reason,p,c.names)
            seen.add(c.reason)
        if len(seen)==4:break
for n in (8,24,64):
    p=[(i,'a','') for i in range(n)]+[(i,'','a') for i in range(n)]
    c=Counter()
    q=compile_once(p,2,work=c)
    assert q.plan==((tuple('a'*n),),)
    print(n,c)
