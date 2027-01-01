from solve243 import *
from random import Random
rng=Random(243)
total=accepted=0
w=Work()
for it in range(72):
    k=rng.randint(2,4);n=rng.randint(2,4)
    data=[{str(i):b'' for i in range(n)}for j in range(k)]
    for j,d in enumerate(data):
        for symbol in [b'x',b'y',b'z']:
            if rng.randrange(5):
                i=rng.randrange(n)
                d[str(i)]+=b'fn '+symbol+b'() { '+str(rng.randrange(2)).encode()+b' }\n'
            d[str(rng.randrange(n))]+=symbol+b'();\n'
    paths,D,B,u,uses=generate(data,w)
    C=[[rng.randrange(20)for j in range(k)]for i in range(n)]
    good=[]
    for X in product(range(k),repeat=n):
        ok=valid(X,u,uses)
        total+=1
        assert ok==(not violation(X,B))
        if ok:good.append(X)
    accepted+=len(good)
    for S in range(1,1<<k):
        v,p=solve(C,B,S,w)
        assert tuple(p)in good and v==min(sum(row[j]for j,row in zip(X,C))for X in good if all(S>>b&1 for b in X))
data=[{y:(b'fn x(){}\n'if x==y else b'')+(b'x();\n'if y=='a' else b'')for y in 'abc'}for x in 'abc']
_,D,B,u,uses=generate(data,w)
for X in [(0,0,0),(1,1,0),(1,0,2)]:assert valid(X,u,uses)and not violation(X,B)
assert not valid((1,0,0),u,uses)and violation((1,0,0),B)
print(total,accepted,w,B)
