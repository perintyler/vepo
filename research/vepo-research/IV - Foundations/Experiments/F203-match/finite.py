from itertools import product,permutations
from functools import cache
steps=0
def check(n):
    global steps
    X=tuple(sum(1<<(n*i+v) for i,v in enumerate(p)) for p in permutations(range(n)))
    @cache
    def matching(mask):
        if not mask:return 0
        ans=0
        for j in range(n):
            if mask>>j&1:
                ans=max(ans,1+matching((mask&~sum(1<<(n*i+j) for i in range(n)))>>n))
        return max(ans,matching(mask>>n))
    for a in range(1<<(n*n)):
        steps+=1
        assert steps<190000
        k=matching(a)
        for x in X:
            rows=[i for i in range(n) if (x&a)>>(i*n)&((1<<n)-1)]
            if len(rows)!=k:continue
            cols=sum(((x&a)>>(i*n))&((1<<n)-1) for i in rows)
            kept=sum(((a>>(i*n))&cols).bit_count() for i in rows)
            assert a.bit_count()-kept<=k*(n-k)
            break
        else:raise AssertionError
    print(n,steps,matching.cache_info().currsize)
for n in range(1,5):check(n)
