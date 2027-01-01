from fractions import Fraction as Q
from random import Random
from itertools import combinations,product
charged=0
def charge(n=1):
    global charged
    assert charged+n<=120000
    charged+=n

def reduce(v,B):
    for w in B:
        if v & (1<<(w.bit_length()-1)):v^=w
    return v
def add(v,B):
    x=reduce(v,B)
    if x:B.append(x)
def rank(V):
    charge()
    B=[]
    for v in V:add(v,B)
    return len(B)

pairs=list(combinations(range(4),2))
menu=pairs+list(combinations(range(4),3))
for E,dual,cost,integral in [([(0,1),(1,2),(2,3)],[2,1,2],5,5),(pairs,[1]*6,6,8)]:
    hit=[[int(u in P and v in P) for u,v in E] for P in menu]
    # path covered by 012 and 23, complete graph by half of every triple
    x=[Q(P in [(0,1,2),(2,3)]) if len(E)==3 else Q(len(P)==3,2) for P in menu]
    assert sum(a*len(P) for a,P in zip(x,menu))==sum(dual)==cost
    assert all(sum(a*b for a,b in zip(x,h))>=1 for h in zip(*hit))
    assert all(sum(a*b for a,b in zip(dual,h))<=len(P) for P,h in zip(menu,hit))
    charge(1<<len(menu))
    assert min(sum(t*len(P) for t,P in zip(bits,menu))
               for bits in product(range(2),repeat=len(menu))
               if all(any(a*b for a,b in zip(bits,h)) for h in zip(*hit)))==integral
    print("prices",cost,integral,charged)
worst=0
for u,v,w in product(range(8),repeat=3):
    vectors=[u,v,w]
    value=rank(vectors)
    if value:
        best=max(Q(rank([a for a,e in zip(vectors,[(0,1),(1,2),(2,3)]) if set(e)<=set(P)]),len(P))
                 for P in menu)
        worst=max(worst,value/best)
assert worst==Q(9,2)
print("no copies",worst,charged)

rng=Random(79)
for _ in range(80):
    n=rng.randrange(3,8)
    prev=[]
    parts=[]
    data=[]
    for c in range(5):
        charge(n)
        rows={i:rng.randrange(128) for i in range(n) if rng.randrange(4)}
        if not rows:continue
        B=[]
        colors={}
        for i,v in rows.items():
            # affine augmentation outside the seven target coordinates
            x=reduce(v,prev)|128
            for j,b in enumerate(B):
                if x&(1<<(b.bit_length()-1)):
                    x^=b
                    colors[i]=j
            if x:
                colors[i]=len(B)
                B.append(x)
        parts.append(colors)
        data.append(rows)
        for v in rows.values():add(v^next(iter(rows.values())),prev)
    for s in range(1<<n):
        score=sum(max(0,len({a for i,a in pi.items() if s>>i&1})-1) for pi in parts)
        actual=rank([row[i]^row[j] for row in data for i,j in combinations(row,2) if s>>i&1 and s>>j&1])
        assert score<=actual
        if s==(1<<n)-1:assert score==actual==len(prev)
print("flags",charged)

def partitions(s):
    charge()
    if s==0:
        yield ()
    else:
        first=s&-s
        for pi in partitions(s^first):
            yield (first,)+pi
            for j,v in enumerate(pi):
                yield pi[:j]+(first|v,)+pi[j+1:]
for n in range(2,8):
    full=(1<<n)-1
    allpi=list(partitions(full))
    for _ in range(18):
        charge(len(allpi)+3*(1<<n))
        packages=[(rng.randrange(1,full+1),rng.randrange(6)) for j in range(7)]
        h=[sum(w for p,w in packages if p&s)-5 for s in range(1<<n)]
        z=[]
        for j in range(n):
            z.append(min(h[s]-sum(v for i,v in enumerate(z) if s>>i&1)
                         for s in range(1<<j,2<<j)))
        best=min(sum(h[s] for s in pi) for pi in allpi)
        assert best==sum(z)
print("partition",charged)

