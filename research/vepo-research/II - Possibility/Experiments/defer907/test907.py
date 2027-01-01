from defer907 import *
from random import Random
rng=Random(901)
def brute(a,c,F,K,low,high):
    V={i for i in a if a[i]!=c[i]}
    obs={j:q for j,(_,q,n) in enumerate(K)}
    base=labels(a,obs)
    results=[]
    for seq in product([0,1],repeat=len(V)):
        if not low<=sum(seq)<=high:continue
        x=toggle(a,{i for i,v in zip(V,seq) if v})
        if valid(x,F):
            on=labels(x,obs)
            results.append((sum(K[j][2] for j in on),sum(K[j][2] for j in on^base)))
    if results:
        u,v=zip(*results)
        return len(results),min(u),u.count(min(u)),min(v),v.count(min(v))
w=Budget()
for j in range(400):
    ids=range(1,1+rng.randrange(1,8))
    a,c=[{i:rng.choice([True,False]) for i in ids} for _ in range(2)]
    def term(n):return tuple(rng.choice([-1,1])*rng.choice([*ids,TRUE]) for _ in range(n))
    F=[term(rng.randrange(1,5)) for _ in range(rng.randrange(10))]
    F=[q for q in F if valid(a,[q]) and valid(c,[q])]
    K=[(0,term(2),rng.randint(-4,4)) for _ in range(rng.randrange(10))]
    d=sum(a[i]!=c[i] for i in a)
    low=rng.randrange(1+d);high=rng.randrange(low,d+1)
    expected=brute(a,c,F,K,low,high)
    for mode in (7,5,3):assert solve(a,c,F,K,low,high,w,mode)==expected
a={1:False,2:False}
b={1:True,2:True}
assert solve(a,b,[],[(0,(1,2),3)],1,1,w)==(2,0,2,0,2)
assert solve(a,b,[(1,-2),(-1,2)],[],1,1,w) is None
print(json.dumps(w,sort_keys=True))
