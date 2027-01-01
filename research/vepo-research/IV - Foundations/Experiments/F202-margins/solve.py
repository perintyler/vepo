from itertools import combinations
from functools import cache
used=0
def tick():
    global used
    assert used<400000
    used+=1
def run(n,d):
    rows=[sum(1<<j for j in v) for v in combinations(range(n),d)]
    X=[]
    def gen(x,c):
        tick()
        if len(x)==n:
            X.append(sum(r<<(n*j) for j,r in enumerate(x)))
            return
        for r in rows:
            h=tuple(v+(r>>j&1) for j,v in enumerate(c))
            if all(v<=d<=v+n-len(x)-1 for v in h):gen(x+[r],h)
    gen([],(0,)*n)
    masks=[sum(1<<i for i,x in enumerate(X) if x>>j&1) for j in range(n*n)]
    @cache
    def ok(S,b):
        tick()
        if S.bit_count()<=1:return True
        if S.bit_count()>1<<b:return False
        groups={tuple(sorted((S&m,S&~m),key=int.bit_count,reverse=True)) for m in masks if 0<(S&m)<S}
        for a,c in sorted(groups,key=lambda x:(x[0].bit_count(),x)):
            if ok(a,b-1) and ok(c,b-1):return True
        return False
    allx=(1<<len(X))-1
    print('tables',n,d,len(X),used,flush=True)
    r=next(b for b in range((n-1)**2+1) if ok(allx,b))
    print('optimal',n,d,r,used,flush=True)
for n in range(2,6):
    for d in range(1,n//2+1):run(n,d)
