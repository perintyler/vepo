from itertools import combinations
from functools import cache
# Search every active set of summaries, creating a record the first time it is requested.
steps=0
def feasible(n,u,q,h):
    def generate(i):
        if n-i>q*h:return
    @cache
    def go(i,records):
        global steps
        steps+=1
        assert steps<400000
        if i>n:return ()
        allbits=(1<<i)-1
        old=set(records)
        full=sum(1<<k for k in range(i) if sum(r>>k&1 for r in records)==u)
        def parts(left,k):
            if not left:
                yield ()
                return
            if k==0 or k*h<left.bit_count():return
            lo=left&-left
            opt=left^lo
            r=opt
            while True:
                piece=r|lo
                if piece.bit_count()<=h and (not(piece&full) or piece in old):
                    for tail in parts(left^piece,k-1):yield (piece,)+tail
                if not r:break
                r=(r-1)&opt
        for cover in parts(allbits,q):
            tail=go(i+1,tuple(sorted(old|set(cover))))
            if tail is not None:return (cover,)+tail
    return go(1,())
for n,u,q,h in [(6,2,3,2),(6,3,2,3),(9,2,3,3),(9,3,2,5),(12,2,4,3),(14,2,4,4),(13,3,3,5)]:
    ans=feasible(n,u,q,h)
    print(n,u,q,h,ans,steps,flush=True)
