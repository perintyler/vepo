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
    for order in (sorted(seq,key=lambda i:-ac(inc[i])),sorted(seq,key=lambda i:-inc[i].bit_count()),list(seq),list(reversed(seq))):
        masks=[0]*count;prices=[1]*count
        for i in order:
            p,j=min((prices[j]+ac(s&inc[i]),j) for j,s in enumerate(masks))
            masks[j]|=1<<i;prices[j]=p
        print(len(seq),prices,ac.cache_info(),flush=True)
