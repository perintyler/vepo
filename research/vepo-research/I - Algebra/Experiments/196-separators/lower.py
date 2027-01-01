from input import *
from broadcast import _count
c=_count(d)
full=(1<<len(d))-1
high=[sum(1<<i for i,x in enumerate(d) if not x>>j&1) for j in range(len(d))]+[full]
for h in range(4,7):
    dp={-1:(0,())}
    for j,hi in enumerate(high):
        options=[]
        for i,(value,path) in dp.items():
            if i>=0 and j<len(d) and not d[j]>>i&1:continue
            q=c(hi&~(d[i] if i>=0 else 0))
            if q<=65536:options.append((value+(1<<max(20-h,(q-1).bit_length())),path+(j,)))
        if options:dp[j]=min(options)
    print(h,dp.get(len(d)))
