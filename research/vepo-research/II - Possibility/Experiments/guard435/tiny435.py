from guard435 import *
from itertools import product
from random import Random
r=Random(435)
L=Work()
total=0
def explicit(t,a,b,O,d,h,edge):
    def vals(x):
        H=t.value(t.old^t.opt^x)
        return H[0][0],H[-1][1]
    cur={(0,0)}
    for k in range(1,d+1):
        todo=set()
        for x,j in cur:
            for bit in [0,*bits(t.opt^x)]:
                y=x^bit
                z=j+int(not bit)
                if z>=len(next(iter(O.values()))):continue
                f,g=vals(y)
                p=a[-k-1]+h-f
                q=b[-k-1]+h-g
                if bit and edge:
                    u,v=vals(x)
                    p=min(p,a[-k]+h-u)
                    q=min(q,b[-k]+h-v)
                if all(C[z]<=i*p+j2*q for (i,j2),C in O.items()):todo.add((y,z))
        if not todo:return k-1
        cur=todo
    return d
for _ in range(20):
    ts={}
    for n in (3,4):
        words=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(words,r.randrange(1,5))) for _ in range(2)]
        A,B=[Counter({s:r.randrange(1,50) for s in words if r.randrange(3)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    a,b=costs(ts,L)
    O=outside(ts,3,L)
    for h in (0,10,35,70,150):
        for d in {len(a)-1,len(a)//2}:
            for e in (True,False):
                assert project(ts[3],a,b,O,d,h,e,L)==explicit(ts[3],a,b,O,d,h,e)
                total+=1
print(total,dict(L))
