from fixed756 import *
from attached_rules import TRUE
from itertools import product

for n in (2,4,8,16,32):
    for cross in (True,False):
        gate=2*n+1
        K=[("f",(gate,TRUE),1)]+[("f",(gate,i),1) for i in range(1,gate)]
        x=dict.fromkeys(range(1,gate+1),False)
        pairs=[(i,i+n) for i in range(1,n+1)] if cross else [(i,i+1) for i in range(1,gate,2)]
        F={(-gate,i,j) for i,j in pairs}
        w=Budget()
        counts=solve((x,set(),F,{},K),w,1)
        assert counts==(1,3**n)
        width='theory-only'
        if n<=8:
            residuals=set()
            for prefix in product((0,1),repeat=n):
                suffix=set()
                for after in product((0,1),repeat=n):
                    v=(None,)+prefix+after
                    if all(v[i] or v[j] for i,j in pairs):suffix.add(after)
                if suffix:residuals.add(frozenset(suffix))
            width=len(residuals)
            assert width==(1<<n if cross else 1)
        print(n,cross,counts,width,w['before'],w['dd_nodes'],w['dd_memo'])
