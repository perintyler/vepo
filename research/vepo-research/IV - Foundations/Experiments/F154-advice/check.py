from itertools import product
from math import log2,comb
from functools import cache
units=0
def tick(k):
    global units
    units+=k
    assert units<=450000
def counts(n,t):
    F=[1]
    for i in range(1,n+1):
        F.append(sum(F[max(0,i-t):i]))
    @cache
    def m(left,prev):
        if left==0:return 1
        tick(min(left,t))
        return sum(m(left-j,j) for j in range(1,min(left,t)+1) if prev+j>t)
    return F[n],m(n,t)
for n in range(2,11):
    for t in range(1,n+1):
        f=c=0
        for x in product([0,1],repeat=n-1):
            tick(2*n)
            pos=[0]+[i+1 for i,v in enumerate(x) if v==0]+[n]
            gaps=[b-a for a,b in zip(pos,pos[1:])]
            if max(gaps)>t:continue
            f+=1
            if all(a+b>t for a,b in zip(gaps,gaps[1:])):c+=1
        assert (f,c)==counts(n,t)
        if n==10:print('n,t,feasible,minimal',n,t,f,c)
for n,t in [(32,5),(64,7),(128,10),(180,15),(256,20)]:
    f,c=counts(n,t)
    print(n,t,'feasible',f/(2**(n-1)),'message bits',log2(c),'max single success',2**(-((n-1)//t)))
print('units',units)
