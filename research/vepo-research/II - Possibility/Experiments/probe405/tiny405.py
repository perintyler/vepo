from probe405 import *
from random import Random
def oracle(d,c,p):
    if not p or not d:
        return 0
    return sum(c.values())+min(sum(oracle(tuple(x for x in d if x[i]==a),
          {x:v for x,v in c.items() if x[i]==a},p-{i}) for a in set(x[i] for x in d)) for i in p)

def verify(d,c):
    n=len(d[0])
    v=oracle(d,c,set(range(n)))
    got=[]
    for mode in [0,1,2]:
        t=learn(d,c,mode,Counter())
        assert all(walk(t,bytes(x))[1]==(bytes(x) in d) for x in product(b'01x',repeat=n))
        got.append(sum(walk(t,s)[0]*w for s,w in c.items()))
    assert got[0]==v and min(got)==v
    return got

r=Random(405)
m=Counter()
for _ in range(100):
    n=r.randint(1,5)
    pool=list(map(bytes,product(b'01',repeat=n)))
    d=tuple(r.sample(pool,r.randint(1,min(5,len(pool)))))
    c=Counter({s:r.randint(1,6) for s in r.sample(pool,r.randint(1,len(pool)))})
    a,b,f=verify(d,c)
    m[b==a,f==a]+=1
print("seed",m)
g=verify((b'000',),Counter({b'110':4,b'101':4,b'010':3,b'001':2}))
print("trap",g)
assert g[:2]==[19,20]
n=18
c=Counter(b'0'*i+b'1'+b'0'*(n-1-i) for i in range(n))
budget=Counter()
try:
    learn((b'0'*n,),c,0,budget)
    assert False
except OverflowError:
    print("guard",dict(budget))
