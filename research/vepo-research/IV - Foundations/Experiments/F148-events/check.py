from itertools import product
from math import prod
from fractions import Fraction as F
cases=[(1,1,1),(3,5,7),(9,9,4),(9,9,1),(9,8,7),(99,99,1),(99,98,40),(999,999,1)]
charge=len(cases)*8**3*90
assert charge<390000
print('charge',charge)
words=list(product(range(2),repeat=3))
def leaf(x,i):
    if not x[i]:return 0
    if x[(i+1)%3]:return 1
    if x[(i+2)%3]:return 2
    return 3
for odds in cases:
    den=prod(a+1 for a in odds)
    wt={x:prod(a**v for a,v in zip(odds,x)) for x in words}
    assert sum(wt.values())==den
    best=F(0)
    for ms in product(range(1,16,2),repeat=3):
        accept=[[x for x in words if m>>leaf(x,i)&1] for i,m in enumerate(ms)]
        joint=set.intersection(*map(set,accept))
        def mass(xs):
            return sum(wt[x] for x in xs)
        marg=[mass(xs) for xs in accept]
        h=mass(joint)
        ratio=F(h*h*den,prod(marg))
        if ratio>best:
            best,mask,prob=ratio,ms,F(h,den)
        for i in range(3):
            j,k=(i+1)%3,(i+2)%3
            marked=mass(x for x in joint if x[i])
            own=marg[i]-den//(1+odds[i])
            assert marked**2*den<=own*marg[j]*marg[k]
            diff=mass(x for x in joint if x[i]!=x[j])
            assert diff**2*den<=prod(marg)
            assert (h-diff)*den<=5*marg[i]*marg[j]
        high=mass(x for x in joint if sum(x)>=2)
        assert high**2*den<=prod(marg)
    print('odds',odds,'max exp Z',best,float(best),'mask',mask,'P',prob)
