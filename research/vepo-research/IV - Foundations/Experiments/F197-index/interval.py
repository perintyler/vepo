from functools import cache
from math import comb
steps=0
def search(u,q,h):
    @cache
    def best(depth,load):
        global steps
        steps+=1
        assert steps<430000
        ans=0
        for k in range(1,len(depth)+1):
            if depth[-k]>=q or max(load[len(load)-k+1:],default=0)>=u:continue
            new=tuple(v+(i>=len(load)-k+1) for i,v in enumerate(load))+(1,)
            nxt=depth+(depth[-k]+1,)
            ans=max(ans,1+best(nxt[-h:],new[-(h-1):] if h>1 else ()))
        return ans
    return best((0,),())
for u in range(1,4):
    for q in range(1,5):
        for h in range(1,6):
            z=search(u,q,h)
            expected=sum(min(h,comb(u+i-1,u-1)) for i in range(1,q+1))
            print(u,q,h,z,expected,steps)
            assert z==expected
