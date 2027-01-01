from random import Random
from collections import Counter
import sys
print(sys.version)
cost=Counter()
rng=Random(149)
def examine(paths,n):
    best=0
    omit=0
    data=[]
    for s in range(1,1<<n):
        cost['choices']+=len(paths)
        assert cost['choices']<=2999900
        seen=blank=0
        for i,P in enumerate(paths):
            for x in P:
                if s>>x&1:
                    seen|=1<<x
                    break
            else:blank|=1<<i
        k=seen.bit_count()
        if k==len(paths) or k==n:return None
        if k>best:best=k;omit=0;data=[]
        if k==best:
            if blank&~omit:data.append((s,blank))
            omit|=blank
    if omit==(1<<len(paths))-1:return best,data
for j in range(12000):
    for n in (5,6,7,8):
        if cost['choices']>=2996500:break
        h=rng.randint(1,n//2)
        paths=tuple(dict.fromkeys((rng.randrange(h),*rng.sample(range(h,n),rng.randint(1,min(4,n-h)))) for _ in range(rng.randint(4,11))))
        if not any(set(a[:-1])&{p[-1] for p in paths} for a in paths):continue
        cost[n]+=1
        answer=examine(paths,n)
        if answer:
            print(n,paths,answer,cost)
            exit()
    else:continue
    break
print(cost)
