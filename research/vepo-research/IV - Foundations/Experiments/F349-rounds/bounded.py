from round_optimum import optimum
from round_plan import schedule
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from random import Random
used=0
def charge(q=1):
    global used
    assert used+q<=350000
    used+=q
def check(n,w,P,b):
    N=1<<n
    bits=[1<<i for i in range(n)]
    @cache
    def direct(active,unseen,remaining):
        if active.bit_count()>=2:return 0
        if unseen.bit_count()==1:
            return w[active]+w[active|unseen] if active else 0
        free=[i for i in bits if i&unseen]
        best=sum(w)+1
        for q in range(max(1,len(free)-1-P*(remaining-1)),min(len(free)-1,P)+1):
            for group in combinations(free,q):
                issued=sum(group)
                y=issued
                cost=0
                while True:
                    charge()
                    cost+=direct(active|y,unseen^issued,remaining-1)
                    if not y:break
                    y=(y-1)&issued
                best=min(best,cost)
        return best
    rows=tuple((x,c) for x,c in enumerate(w) if c)
    opt=optimum(n,rows,workers=P,limit=b)
    fast=schedule(n,rows,workers=P,limit=b)
    assert opt.risk==Q(direct(0,N-1,b),sum(w))<=fast.risk
    assert len(opt.batches)<=b
    missed=0
    for x in range(N):
        charge(n)
        unseen=N-1
        root=opt.parent.index(None)
        omit=root
        for batch in opt.batches:
            mask=sum(bits[root if j==omit else j] for j in batch)
            assert mask.bit_count()==len(batch)<=P and mask&unseen==mask
            if (x&~unseen)==0 and (x&mask).bit_count()==1:
                omit=opt.parent[(x&mask).bit_length()-1]
            unseen^=mask
        assert unseen==bits[omit]
        missed+=w[x]*int((x&~unseen).bit_count()==1)
    assert Q(missed,sum(w))==opt.risk
    return int(opt.risk<fast.risk)
rng=Random(349)
trials=better=0
for n in range(2,7):
    for seed in range(2 if n==6 else 3):
        w=[rng.randrange(7) for _ in range(1<<n)]
        if seed==0:
            w=[int(x.bit_count()==2 and x//(x&-x)!=3) for x in range(1<<n)]
            w[1]=n
        for P in range(1,n):
            for b in range((n-2)//P+1,n):
                better+=check(n,w,P,b)
                trials+=1
    print(n,trials,better,used)
print("units",used)

