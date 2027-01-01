from pathlib import Path
from hashlib import sha256
import random
from fractions import Fraction
from itertools import product
src=(Path(__file__).resolve().parents[1]/'F269-hidden/sharp.py').read_bytes()
assert sha256(src).hexdigest()=='94541982ac7e26dd0d953e7f49888c591e1df8c72a71bdb580dc9c224b2c7f57'
exec(src.decode().split('for m in range(4,19,2):')[0])
rng=random.Random(271)
instances=[(4,[6,2],3),(4,[12,4,1],3),(6,[8,2],3),(6,[16,4,1],2)]
configs={m:words(m) for m in (4,6)}
def extent(scales,m):
    _,U,V,W=configs[m]
    if not scales:return len(U)+len(V)
    d=scales[1] if len(scales)>1 else 1
    k=scales[0]//(2*d) if len(scales)>1 else 1
    return (2*len(U)+sum(map(len,W)))*scales[0]+k*extent(scales[1:],m)
reserved=count+sum(extent(s,m)*len(s)*c for m,s,c in instances)+sum(5**m for m in (4,6))
assert reserved<420000
print('reserved',reserved)
def make(scales,m):
    global count
    root,U,V,W=configs[m]
    if not scales:return U+V if rng.randrange(2) else V+U
    L=scales[0]
    a=[rng.randrange(L+1) for _ in W]
    left=U*L+sum((q*x for q,x in zip(W,a)),())
    right=sum((q*(L-x) for q,x in zip(W,a)),())+U*L
    k=L//(2*scales[1]) if len(scales)>1 else 1
    blocks=[left]+[make(scales[1:],m) for _ in range(k)]+[right]
    word=sum(blocks,())
    assert len(word)==extent(scales,m)
    if len(scales)>1:
        # For each adjacent pair check every label of one reaches a known
        # last occurrence in its final w positions. Reverse for the next.
        # Common adjacency in these two windows bridges every such pair.
        for b in blocks:
            assert len(b)>=m+1
            assert set(b[:m+1])==set(b[-m-1:])==set(range(m))
        for b in blocks[1:-1]:
            assert b[:len(U)]==U and b[-len(U):]==U
    last={}
    for i,x in enumerate(word):
        assert count<reserved
        count+=1
        if x in last:assert 0<i-last[x]<=m+1 and (i-last[x])%2
        last[x]=i
    return word
for m,s,c in instances:
    even=None
    for _ in range(c):
        q=label(make(s,m))
        if even is None:even=set(q[::2])
        assert even==set(q[::2])
    print('tree',m,s,c,len(q))

for m in (4,6):
    basis=configs[m][-1]
    rows=[[Fraction(q.count(i)) for q in basis]+[Fraction(i==j) for j in range(m)] for i in range(m)]
    for i in range(m):
        j=next(j for j in range(i,m) if rows[j][i])
        rows[i],rows[j]=rows[j],rows[i]
        rows[i]=[x/rows[i][i] for x in rows[i]]
        for j in range(m):
            if j!=i:rows[j]=[x-rows[j][i]*y for x,y in zip(rows[j],rows[i])]
    inv=[r[m:] for r in rows]
    norm=max(sum(map(abs,r)) for r in inv)
    offsets=set()
    for a in product(range(5),repeat=m):
        assert count<reserved
        count+=1
        v=tuple(sum(x*q.count(i) for x,q in zip(a,basis)) for i in range(m))
        assert tuple(sum(x*y for x,y in zip(r,v)) for r in inv)==a
        offsets.add(v)
    assert len(offsets)==5**m
    print('injective',m,len(offsets),'inverse norm',norm)
assert count<=reserved
print('total',count)
