from functools import cache
from collections import Counter
cnt=Counter()
def create(full):
    @cache
    def value(u,h,k,seen):
        assert cnt['states']<440000
        cnt['states']+=1
        if not u:return h,(0,h,0)
        opts=[]
        loss=0
        for q in range(1,u+1):
            loss+=value(u-q,h+q-1,k,True)[0]
            if seen:
                opts.append((((q+1)<<u)+loss+value(u-q,h+q,k,True)[0],(q,0,1)))
            if k==1:
                if q==u:opts.append((((q+h)<<u)+loss,(q,h,0)))
            else:
                for t in (range(h+1) if full else sorted({0,h})):
                    opts.append((((q+t)<<u)+loss+value(u-q,h-t,k-1,seen)[0],(q,t,0)))
            assert cnt['actions']+len(opts)<2850000
        cnt['actions']+=len(opts)
        return min(opts)
    return value
pick=create(False)

