from functools import cache
from itertools import product,combinations
from collections import Counter

units=0
def charge():
    global units
    assert units<750000
    units+=1

def search(n,d):
    universe=(1<<(3**n))-1
    sites=[]
    for g in range(n):
        stride=3**g
        chunk=((1<<stride)-1)*(universe//((1<<(3*stride))-1))
        sites.extend(chunk<<(stride*i) for i in range(3))
    stats=Counter()
    @cache
    def solve(s,g,k):
        charge()
        stats[k,g]+=1
        if s.bit_count()<=1:return ()
        if s.bit_count()>1<<k:return None
        qs=list(range(3*g))
        if g<n:qs.append(3*g)
        # Untouched groups are interchangeable. In an untouched group
        # only position zero needs consideration until it is used.
        pairs=list(combinations(qs,2))
        if g+1<n:pairs.append((3*g,3*g+3))
        seen=set()
        candidates=[]
        for i,j in pairs+[(i,-1) for i in qs]:
            charge()
            x=(sites[i]^(sites[j] if j>=0 else 0))&s
            y=x^s
            if not x or not y:continue
            if x.bit_count()<y.bit_count():x,y=y,x
            if x.bit_count()>1<<(k-1) or x in seen:continue
            seen.update((x,y))
            h=max(g,1+max(i,j)//3)
            candidates.append((x.bit_count(),i,j,h,x,y))
        for _,i,j,h,x,y in sorted(candidates):
            a=solve(x,h,k-1)
            if a is not None:
                b=solve(y,h,k-1)
                if b is not None:return (i,j,a,b)
        return None
    result=solve(universe,0,d)
    print(n,d,result is not None,stats,units,flush=True)
    if result is not None:
        def check(s,policy,k):
            charge()
            if not policy:
                assert s.bit_count()==1
                return
            assert k>0
            i,j,a,b=policy
            x=(sites[i]^(sites[j] if j>=0 else 0))&s
            y=x^s
            if x.bit_count()<y.bit_count():x,y=y,x
            check(x,a,k-1)
            check(y,b,k-1)
        check(universe,result,d)
    return result is not None
for n,d in [(3,5),(5,8),(8,13)]:
    search(n,d)
print('charged incl replay',2*units)
