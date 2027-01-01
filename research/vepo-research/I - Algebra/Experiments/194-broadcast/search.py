from input import *
from functools import lru_cache
from progress import _bits
from lanes import balance
n=len(d);full=(1<<n)-1
chains=[]
for i in range(n):
    chains.append(max((chains[j] for j in _bits(d[i]^(1<<i))),key=len,default=[])+[i])
A=max(chains,key=len)
g=graph(range(n))
@lru_cache(50000)
def count(s):
    if not s:return 1
    b=s&-s
    return count(s^b)+count(s&g[b.bit_length()-1])
def windows(a):
    for t in range(len(a)+1):
        lo=d[a[t-1]] if t else 0
        hi=sum(1<<i for i in range(n) if t==len(a) or not d[i]>>a[t]&1)
        yield hi^lo
def solve(a):
    win=sorted(set(windows(a)),key=count,reverse=True)
    w=[x for x in win if count(x)>256 and not any(x!=y and not x&~y for y in win)]
    vs=[]
    for s in w:
        vs.extend(sorted([i for i in _bits(s) if i not in vs],key=lambda i:-sum(t>>i&1 for t in w)))
    print(len(w),len(vs),[count(s) for s in w],flush=True)
    links=[[s for s in w if s>>i&1] for i in vs]
    calls=0
    def go(j,l,r):
        nonlocal calls
        if j==len(vs):return l,r
        b=1<<vs[j]
        for a in range(2 if j else 1):
            calls+=1
            if calls>300000:raise OverflowError
            z=b|(l if a else r)
            if any(count(z&s)>256 for s in links[j]):continue
            h=go(j+1,z if a else l,r if a else z)
            if h:return h
    try:print(go(0,0,0),calls)
    except OverflowError:print('cutoff')
solve(A)
