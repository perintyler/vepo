from pathlib import Path
from collections import Counter
from functools import lru_cache
from itertools import product
import hashlib,re,random
old=Path(__file__).parent.parent/'names86'
src=(old/'online.py').read_text()
assert hashlib.sha256(src.encode()).hexdigest()=='e9203d22c3747d560072d2593f0e492e87f8113532f25393a6316ded8a818480'
exec(src[src.index('def classify'):src.index('class Online')])
def queries(n):
    return [(i,j) for i in range(n) for j in range(i+1,n+1)]
def tiny(n,s):
    # Enumerate possible first advice class. One bit means its complement is the other.
    N=1<<n
    full=(1<<N)-1
    tests=[sum(1<<x for x in range(N) if x>>i&1) for i in range(n)]
    truth=[sum(1<<x for x in range(N) if not x>>i&((1<<(j-i))-1)) for i,j in queries(n)]
    @lru_cache(None)
    def depth(C,Y):
        if not C&Y or not C&~Y:return 0
        return 1+min(max(depth(C&x,Y),depth(C&~x,Y)) for x in tests if C&x and C&~x)
    def cost(C):return max(depth(C,y) for y in truth)
    if s:
        z=min((max(cost(a),cost(full^a)),a) for a in range(1<<(N-1)))
    else:z=(cost(full),full)
    print('minimax',n,s,z,'states',depth.cache_info().currsize)
    return depth.cache_info().currsize
assert sum(tiny(n,s) for n in range(1,5) for s in (0,1))<2000000
unit=b'var qx int // \n'
other=unit[:-2]+b'.\n'
added=unit.replace(b'qx',b'qy')
header=b'package p\n'
H=len(header)
W=len(unit)
def make(x):
    return header+b''.join((other if b else unit)+unit for b in x)
def ask(parent,i,j):
    a=H+2*i*W
    b=H+(2*j-1)*W
    child=parent[:a]+added+parent[a:b]+parent[b+W:]
    assert parent!=child
    p=classify(parent)
    c=classify(child)
    assert p and c
    return p[0]==c[0]
class Flags:
    def __init__(self,x,s):
        self.n=len(x)
        self.w=(len(x)+s-1)//s if s else len(x)
        self.a=[any(x[i:i+self.w]) for i in range(0,len(x),self.w)] if s else []
        assert len(self.a)<=s
    def ask(self,p,i,j):
        probes=meta=0
        ok=True
        while i<j:
            right=min(self.n,i+self.w)
            if self.a and i%self.w==0 and right<=j:
                meta+=1
                if self.a[i//self.w]:
                    ok=False
                    break
                i=right
            else:
                probes+=1
                if p[H+i*2*W+W-2]!=32:
                    ok=False
                    break
                i+=1
        return ok,probes,meta
rng=random.Random(891)
count=0
for n in [3,4,6,32]:
    sets=list(product([0,1],repeat=n)) if n<10 else [tuple([0]*n)]+[tuple(rng.random()<.08 for _ in range(n)) for i in range(18)]
    totals={}
    for x in sets:
        p=make(x)
        idx={s:Flags(x,s) for s in (0,1,2,4,8,16,32) if s<=n}
        for i,j in queries(n):
            val=ask(p,i,j)
            assert val==(not any(x[i:j]))
            for s,a in idx.items():
                count+=1
                got,t,r=a.ask(p,i,j)
                assert got==val and t<=min(n,2*a.w)
                m=totals.setdefault(s,[0,0,0,0])
                m[0]+=t
                m[1]=max(m[1],t)
                m[2]+=r
                m[3]+=1
    print(n,totals)
print('queries',count)
assert count<=300000
