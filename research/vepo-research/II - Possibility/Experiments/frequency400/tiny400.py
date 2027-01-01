from frequency400 import *
from random import Random
r=Random(400)
w=0
for j in range(45):
    H=[(-1)**i*i for i in range(3,3+j%6)]
    M=Counter()
    for k in range(40):
        s={i for i in range(1,len(H)+3)if r.randrange(2)}
        if 1 in s:s.add(2)
        M[frozenset(s)]+=1
    out=Counter()
    for a,n in M.items():
        for b,m in M.items():
            w+=1
            if {1,2}<=a^b:
                t=sum(all((abs(v)in s)!=(v>0)for s in (a,b))for v in H)
                out[t]+=n*m
    assert hist(M,H,1,2)==out
print('passed',45,w)
