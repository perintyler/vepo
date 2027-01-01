from itertools import product
from fractions import Fraction as F
from math import comb
from chain_learner import candidates, inspect, verify

opts=list(candidates(8))
units=sum(7**m*2**m*m for m in range(1,5))+300000
assert units<=750000
def dispatch(f,x):
    batches=[]
    def probe(row):
        batches.append(row)
        return tuple(i==0 if s=="B" else i==4 and bool(x) for s,i in row)
    log=inspect(f,probe,budget=11)
    cut,w=verify(log)
    assert bool(w)==bool(x)
    return len(batches[0]),len(batches[1]) if len(batches)>1 else 0
table={(f,x):dispatch(f,x) for f in opts for x in range(2)}
for f in opts:print(f,table[f,0],table[f,1])

def tail(k):
    if k==0:return (F(1),)*3
    return F(1,k+1),F(3,4)*F(2,3)**k,F(1,4)+F(3,4)*F(1,3)**k
def law(m,h):
    return tuple(sum((-1)**i*comb(h,i)*tail(m-h+i)[j] for i in range(h+1))
                 for j in range(3))
def optimum(m):
    return [min((k+5*m*t[j],k) for k,t in enumerate(map(tail,range(m+1))))
            for j in range(3)]
for m in range(1,5):
    best=[1000]*3
    rows=[(t,law(m,sum(t))) for t in product(range(2),repeat=m)]
    if m<=2:assert all(len(set(v))==1 for _,v in rows)
    for policy in product(opts,repeat=m):
        cost=[0]*3
        for bits,prob in rows:
            results=[table[f,x] for f,x in zip(policy,bits)]
            n=sum(a for a,b in results)
            if all(b for a,b in results):n+=sum(b for a,b in results)
            for i in range(3):cost[i]+=n*prob[i]
        best=list(map(min,best,cost))
    assert best==[5*m+x for x,k in optimum(m)]
    print("checked",m,best)
for m in (10,100,1000):
    print(m,[(k,round(float(x),4)) for x,k in optimum(m)])
print("units",units)
