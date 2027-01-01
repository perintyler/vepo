from collections import Counter
from git_replay import Index
from locate import capacity,locate
from source import paths,TIP,base,scripts
print(TIP,len(base),len(scripts),sorted(Counter(p.count(b'/')+1 for p in paths).items()))
for r in (1,2,3,4,6):
    for first in (False,True):
        total=empty=0
        for p in sorted(paths):
            n=1+p.count(b'/')
            q=next(k for k in range(1,n+2) if capacity(k,r,1 if first else k)>=n) if r>1 or not first else None
            if q is None:
                break
            e=next(s for s in range(1,q+1) if capacity(q,r,s)>=n)
            ok,t=locate(Index(),p,q,r,e)
            assert ok and sum(t)<=e and len(t)<=r
            total+=q
            empty+=sum(t)
        else:
            print('rounds empty_first worst empty',r,first,total,empty)
