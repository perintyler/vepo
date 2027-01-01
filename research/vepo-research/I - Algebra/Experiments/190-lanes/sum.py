from input import *
from functools import lru_cache
for seq,count in [(F,2),(range(len(jobs)),3)]:
    d=h.base.index.down
    inc={i:sum(1<<j for j in seq if not (d[i]>>j|d[j]>>i)&1) for i in seq}
    @lru_cache(None)
    def ac(s):
        if not s:return 1
        i=(s&-s).bit_length()-1
        return ac(s^(1<<i))+ac(s&inc[i])
    for k in ((2,3) if count==2 else (3,4,5)):
        best=None
        for penalty in (0,0.125,0.33,0.7):
            masks=[0]*k;prices=[1]*k
            for i in sorted(seq,key=lambda i:-inc[i].bit_count()):
                a,j=min((ac(s&inc[i])+penalty*prices[j],j) for j,s in enumerate(masks))
                prices[j]+=ac(masks[j]&inc[i])
                masks[j]|=1<<i
            best=min(best or (max(prices),prices),(max(prices),prices))
        print(len(seq),k,best,flush=True)
