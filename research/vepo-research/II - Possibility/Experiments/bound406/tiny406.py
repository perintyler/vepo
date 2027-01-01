from bound406 import *
from random import Random
for n in (18,256):
    D=(b'0'*n,)
    R={b'0'*i+b'1'+b'0'*(n-1-i):1 if n==18 else 1+i*37%101 for i in range(n)}
    order={D[0]:sorted(range(n),key=lambda i:-list(R.values())[i])}
    b=Budget()
    lb=bound(D,R,order,b)
    cost=sum(i*w for i,w in enumerate(sorted(R.values(),reverse=True),1))
    assert lb==[cost]*4
    print("wide",n,cost,lb,dict(b))
D=(b'00',b'11')
C=Counter([b'01',b'10'])
print("cross",assess(D,C,learn(D,C,0,Counter()),Budget()))
vals=[]
for a,b in product(D,repeat=2):
    z=0
    for d in D:
        z+=min(sum(s[i]!=d[i] and 1 or 2 for s,w in zip(C,(a,b)) if w==d) for i in (0,1))
    vals.append(z)
print("assignment",vals)
assert max(vals)==3
r=Random(406)
b=Budget()
rows=[]
for _ in range(256):
    n=r.randint(2,6)
    pool=list(map(bytes,product(b'01',repeat=n)))
    d=tuple(r.sample(pool,r.randint(1,min(5,len(pool)))))
    c=Counter({s:r.randint(1,6) for s in r.sample(pool,r.randint(1,len(pool)))})
    rows.append(assess(d,c,learn(d,c,0,Counter()),b))
print("total",list(map(sum,zip(*rows))),"tight",[sum(x[j]==x[-1] for x in rows) for j in range(8)])
print(dict(b))
