from pairs502 import *
from itertools import product
def policies(d,s,pos):
    if not d or not pos or not s:return {tuple(0 for _ in s)}
    rows=set()
    for j in pos:
        choices=[]
        for b in set(k[j] for k in s):
            sub=[i for i,k in enumerate(s) if k[j]==b]
            tails=policies({k for k in d if k[j]==b},[s[i] for i in sub],pos-{j})
            choices.append([dict(zip(sub,y)) for y in tails])
        for q in product(*choices):
            z=[1]*len(s)
            for row in q:
                for i,a in row.items():z[i]+=a
            rows.add(tuple(z))
    return rows
rng=random.Random(502)
w=Work()
cases=loss=0
for _ in range(300):
    n=3
    words=list(map(bytes,product(b'abc',repeat=n)))
    d=set(rng.sample(words,rng.randrange(7)))
    s=rng.sample(words,5)
    v={k:{0:4,1:rng.randrange(-2,3),2:rng.randrange(-2,3)} for k in s}
    t=FileDictionary(n,d,d,dict.fromkeys(s,1),w)
    m=FileCosts(t,{},w)
    solve=build(t,graph(t,m,w),v,w)
    rows=policies(d,s,set(range(n)))
    for x in range(4):
        gaps=solve(x,t.fixed,3)
        for b in (1,2):
            a,z=(profile(t,v,y) for y in (x,x^b))
            p,q,r=[min(sum(h*c[k] for h,k in zip(row,s)) for row in rows) for c in (a,z,Counter(a)+Counter(z))]
            assert r-p-q==gaps.get(b,0)
            cases+=1
            loss+=r>p+q
print(cases,loss)
