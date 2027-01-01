from pathlib import Path
from itertools import combinations,product
import json,math,random
def bits(s):
    return [i for i in range(s.bit_length()) if s>>i&1]
def plan(scopes):
    first=scopes[0]
    width=max(s.bit_count() for col in first for s in col)
    donors=[]
    for i,col in enumerate(first):
        assert sum(col)==(1<<sum(x.bit_count() for x in col))-1
        if len(col)>1 and all(len(z[i])==1 for z in scopes[1:]):
            donors.append(i)
    for q in scopes[1:]:
        extra=[]
        for i,(a,b) in enumerate(zip(first,q,strict=True)):
            assert sum(a)==sum(b)
            if any(not any(x&y==x for y in b) for x in a):extra.append(i)
        if len(extra)>1:return None
    return next((z for n in range(len(donors)+1) for z in combinations(donors,n)
                 if math.prod(len(first[i]) for i in z)>=width),None)
def digits(v,sizes):
    out=[]
    for n in sizes:
        v,j=divmod(v,n)
        out.append(j)
    assert v==0
    return out
def pack(xs,sizes):
    v=0
    for a,b in reversed(list(zip(xs,sizes,strict=True))):
        assert 0<=a<b
        v=v*b+a
    return v
def select(first,donors,number):
    z=digits(number,map(len,first))
    t=pack((z[i] for i in donors),(len(first[i]) for i in donors))
    return tuple(x[t%len(x)] for x in (bits(row[j]) for row,j in zip(first,z)))
def inverse(first,donors,x):
    v=pack([next(j for j,m in enumerate(r) if m>>i&1) for r,i in zip(first,x)],map(len,first))
    return v if select(first,donors,v)==tuple(x) else None
def locate(first,donors,query):
    z=[]
    t=0
    demand=False
    for row,m in zip(first,query,strict=True):
        j=next((j for j,x in enumerate(row) if x&m==x),None)
        if j is None:
            assert not demand
            demand=True
            j=next(j for j,x in enumerate(row) if x&m)
            t=bits(row[j]).index(bits(row[j]&m)[0])
        z.append(j)
    for i in donors:
        assert sum(first[i])==query[i]
        t,z[i]=divmod(t,len(first[i]))
    assert not t
    return pack(z,map(len,first))
if __name__=='__main__':
    rng=random.Random(8001)
    for fan in (1,10000):
        scopes=json.loads(Path(str(fan)+'.json').read_text())
        first=scopes[0]
        donor=plan(scopes)
        assert donor is not None
        n=math.prod(map(len,first))
        print('plan',fan,n,donor,math.prod(len(first[i]) for i in donor),len(scopes))
        spec=dict(first=first,donors=donor,size=n)
        Path('code'+str(fan)+'.json').write_text(json.dumps(spec))
        samples=[]
        for v in [0,n//2,n-1]+[rng.randrange(n) for _ in range(150)]:
            x=select(first,donor,v)
            assert inverse(first,donor,x)==v
            samples.append((v,x))
        for q in scopes[1:]:
            for j in range(25):
                cell=[rng.choice(r) for r in q]
                v=locate(first,donor,cell)
                x=select(first,donor,v)
                assert all(m>>i&1 for i,m in zip(x,cell))
                samples.append((v,x))
        print('samples',len(samples))
        Path('samples'+str(fan)+'.json').write_text(json.dumps(samples))
