from curves import *
from itertools import product
import random
def direct(primary,plan):
    for row in product(*(range(len(a)) for a in primary)):
        out=[]
        for i,j in enumerate(row):
            donors,k,m=plan.get(i,([],1,0))
            v=0
            for p in donors:v=v*len(primary[p])+row[p]
            s=primary[i][j]
            choices=list(bits(s&m or s))
            out.append(choices[v%len(choices)])
        yield out
def covers(seq,t):
    return len({tuple(next(i for i,m in enumerate(c) if m&x) for c,x in zip(t,row)) for row in seq})==size(t)
def check(fan):
    lo,hi,top,bottom,P=json.loads(Path(str(fan)+'.json').read_bytes())
    n=sum(w for _,w in lo)
    lower=[1]*(n+1)
    upper=[math.prod(map(len,top))]*(n+1)
    single=[split(sum(r),[x for a,w in hi for x in a[i]]) for i,r in enumerate(top)]
    assert single==[split(sum(r),[x for a,w in lo for x in a[i]]) for i,r in enumerate(top)]
    def le(t,y):return all(all(any(a&b==a for b in q) for a in x) for x,q in zip(t,y))
    for p,claims,plan in json.loads(Path('proof'+str(fan)+'.json').read_bytes()):
        forced=sum(w for t,w in lo if le(t,p))
        for k in range(forced):lower[k]=max(lower[k],size(p))
        for q in claims:
            extra=[i for i in range(len(p)) if not le([p[i]],[q[i]])]
            if extra:
                i,=extra
                cols,cap,m=plan[str(i)]
                assert i not in cols and len(cols)==len(set(cols))
                assert all(len(q[j])==1 for j in cols)
                assert max((m&s).bit_count() for s in p[i])<=cap<=math.prod(len(p[j]) for j in cols)
                assert all(s&m for s in q[i])
        miss=sum(w for t,w in hi if t not in claims)
        for k in range(miss,n+1):upper[k]=min(upper[k],size(p))
    if fan==1:
        for v in [84,56]:
            seq=[[1<<j for j in row] for row in json.loads(Path(str(v)+'seq.json').read_bytes())]
            miss=sum(w for t,w in hi if not covers(seq,t))
            for k in range(miss,n+1):upper[k]=min(upper[k],len(seq))
    assert all(x<=y for x,y in zip(lower,upper))
    print(fan,'single0',size(single),'exact',sum(x==y for x,y in zip(lower,upper)),n+1)
    breaks=[j for j in range(n+1) if not j or (upper[j-1],lower[j-1])!=(upper[j],lower[j])]
    print('k lb ub',[(j,lower[j],upper[j]) for j in breaks])
check(1)
check(10000)
rng=random.Random(8301)
valid=0
for _ in range(200):
    def part():
        return [list(split(7,[rng.randint(1,7)])) for _ in range(4)]
    a=part()
    b=[part() for _ in range(2)]
    # Make mostly single-coordinate exceptions.
    for q in b:
        j=rng.randrange(4)
        for i in range(4):
            if i!=j:q[i]=[7] if rng.randrange(2) else a[i]
    found=plan(a,b)
    if found is not None:
        valid+=1
        assert all(covers(direct(a,found),q) for q in b+[a])
print('tiny',valid)
