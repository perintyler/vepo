from functools import cache
from math import inf
from collections import Counter
work=Counter()
@cache
def cap(y,k,x,seen):
    if y<=0:return inf
    if x<0:return -1
    if k==0:return inf if y==1 and not seen else x+(not seen)
    if y==1:return inf
    work['cap']+=x+1
    return max(q+min(cap(y,k-1,x,seen),cap(y-1,k,x+1-q,True)) for q in range(1,x+2))
@cache
def game(n,p,t,a,paid):
    # n untested, p outstanding paths, t calls, a active, paid known-active fills
    # return worst final regret at original count P carried as global
    if n==0:
        if not a:return 0
        return paid+p-(P-min(a,P)) if p<=t else inf
    if t<=0:return inf
    if p==0:return paid-(P-min(a+n,P))
    best=inf
    for q in range(n+1):
        for known in range(int(a>0)+1):
            if not q+known:continue
            # new path, or previously covered path for untested only
            for fresh in ([1,0] if P>p and q and not known else [1]):
                score=0
                for r in range(q+1):
                    work['game']+=1
                    child=game(n-q,p-int(fresh and known+r>0),t-1,a+r,paid+known)
                    score=max(score,child)
                best=min(best,score)
    return best
for P in range(1,9):
    game.cache_clear()
    for n in range(1,12):
        for k in range(6):
            optimum=game(n,P,P+k,0,0)
            g=next(i for i in range(P) if n<=cap(P-i,k,i,False))
            assert g==optimum,(P,n,k,g,optimum)
    print(P,work,flush=True)
    if work.total()>1600000:break
for y in range(2,7):
    for k in range(1,y):
        print(y,k,[cap(y,k,x,False) for x in range(10)])
assert work.total()<3000000

