from static441 import *
from itertools import product
from random import Random
r=Random(441)
L=Work()
count=0
for _ in range(20):
    ts={}
    for n in [3,4]:
        words=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(words,r.randint(1,4))) for j in range(2)]
        A,B=[Counter({s:r.randint(1,25) for s in words if r.randrange(2)}) for j in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    a,b=costs(ts,L)
    other=per_length(ts[4],L)
    O={(4-i,i):[evaluate(f,4-i,i) for f in other[::-1]] for i in range(5)}
    t=ts[3]
    for h in [0,10,30,50,100]:
        cur={0}
        H=t.value(t.old^t.opt)
        ref=0 if all(v[0]+evaluate(H,p,q)<=p*(a[-1]+h)+q*(b[-1]+h) for (p,q),v in O.items()) else -1
        if ref==-1:cur=set()
        for k in range(1,len(a)):
            new=set()
            for x in cur:
                for s in [0,*bits(t.opt^x)]:
                    y=x|s
                    j=k-y.bit_count()
                    if j>=len(other):continue
                    H=t.value(t.old^t.opt^y)
                    if all(v[j]+evaluate(H,p,q)<=p*(a[-k-1]+h)+q*(b[-k-1]+h) for (p,q),v in O.items()):new.add(y)
            if not new:break
            ref=k
            cur=new
        assert sweep(t,a,b,O,len(a)-1,h,L,{})==ref
        count+=1
print(count,dict(L))
