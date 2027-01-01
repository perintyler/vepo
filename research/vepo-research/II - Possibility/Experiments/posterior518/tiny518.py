from posterior518 import *
from itertools import product
from random import Random
rng=Random(518)
W=list(map(bytes,product(b'abc',repeat=3)))
w=Work()
cases=0
for _ in range(200):
    keys=rng.sample(W,6)
    p=[tuple({s for s in keys if rng.randrange(4)==0} for _ in range(2)) for i in range(5)]
    v={s:{0:5,1:-1,2:1,4:rng.randrange(-1,2),8:-1,16:rng.randrange(-1,2)} for s in rng.sample(W,10)}
    C=[(-i,j) for i in range(1,6) for j in range(1,6) if i!=j and rng.randrange(8)==0]
    rep,R=quotient(set(range(1,6)),C,w)
    cubes=[(sum(1<<(i-1) for i in y),sum(1<<(i-1) for i in f)) for y,f in partition(set(rep.values()),R,w)]
    projection,rows,T,M,menus=setup(p,set(),v,rep,cubes,w)
    if not T:continue
    ds=groups(T[3],M[3],projection,cubes,w)
    expect=defaultdict(Counter)
    for mask in range(32):
        if any(mask>>(-i-1)&1 and not mask>>(j-1)&1 for i,j in C):continue
        d=T[3].encode(assemble(p,set(),mask))
        for s,row in v.items():expect[d][s]+=sum(a for i,a in row.items() if not i or i&mask)
        cases+=1
    assert ds.keys()==expect.keys()
    for d,c in ds.items():
        q=profile(rows[3],moments(c,w),w)
        assert q==expect[d]
        best=solve(T[3],d,menus[3],q,w,w)[0]
        K=[s for s in keys if T[3].index.get(s,0)&d]
        def brute(Q,K,J):
            if not K or not J:return 0
            return sum(Q.values())+min(sum(brute({s:v for s,v in Q.items() if s[j]==x},[s for s in K if s[j]==x],J-{j}) for x in b'abc') for j in J)
        assert brute(q,K,{0,1,2})==best
t=FileDictionary(2,{b'aa'},set(),{b'ab':1,b'ba':1},w)
assert min(t.direct(t.old))+t.mass==3
print('tiny',cases)
