from itertools import product
from math import comb
from collections import Counter
bits=(0,1)
X=list(product(bits,repeat=4))
def f(x):return (x[0]&x[1])|(x[2]&x[3])
def run(x,p,a,b):
    c=0
    for i in (p,1-p):
        c+=1
        j=(a,b)[i]
        if x[2*i+j]:
            c+=1
            if x[2*i+1-j]:return c,1
    return c,0
def guess(x,a,b):
    p=a^b
    j=(a,b)[p]
    if x[2*p+j]: return 1 if x[2*p+1-j] else None
    return 0 if not x[2*(1-p)+(a,b)[1-p]] else None
for x in X:
    trials=[run(x,*u) for u in product(bits,repeat=3)]
    assert {z for c,z in trials}=={f(x)}
    costs=[c for c,z in trials]
    assert costs[0]+costs[-1]<=6
    assert min(costs)==2 and costs.count(2)>=2 and costs.count(4)<=2
    issued={guess(x,a,b) for a,b in product(bits,repeat=2)}-{None}
    assert issued=={f(x)}
    print(''.join(map(str,x)),f(x),costs[0],costs[-1],sorted(Counter(costs).items()))
for t in range(1,9):
    frequencies=Counter()
    for v in product(bits,repeat=2*t):
        costs=[run((a,1-a,b,1-b),0,0,0)[0] for a,b in zip(v[::2],v[1::2])]
        frequencies[sum(costs)-2*t]+=1
    assert all(frequencies[k]==comb(2*t,k) for k in range(2*t+1))
    print(t,sorted(frequencies.items()))
print('policy evaluations',16*12+sum(t*4**t for t in range(1,9)))
