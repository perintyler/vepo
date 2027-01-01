from collections import defaultdict
from math import exp
ops=0
for d in (2,3,4,5,6,7,8):
    steps=4*d*d
    for true in (False,True):
        den=2*d
        dist={0:1}
        spend=0
        for i in range(steps):
            Y=defaultdict(int)
            spend=den*(spend+sum(dist.values()))
            for s,p in dist.items():
                assert ops<220000
                ops+=1
                for z in (-1,1):
                    t=s+2*d*z-1
                    if t> -2*d*d:Y[t]+=p*(d+z*true)
            dist=Y
        spent=spend/den**steps
        rejected=1-sum(dist.values())/den**steps
        if true:assert rejected<=exp(-1)
        else:assert spent<=4*d*d
        print(d,true,round(spent,5),round(rejected,5),ops)
