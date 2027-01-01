from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
from prefixes import optimize
from prefixes import volume
from broadcast import _count,_window
from progress import _bits
from itertools import combinations
c=_count(d)
windows=Counter(_window(d,a,i,i+1)[1] for i in range(len(a)+1))
ordered=sorted(windows,key=c,reverse=True)
def score(m):
    x,y=m
    p=q=0
    for w in ordered:
        i,j=c(w&x),c(w&y)
        if max(i,j)>256:return (1<<62,)*2
        p+=windows[w]*i*j
        q+=windows[w]*volume(i,j)
    return p,q
vs=[1<<i for i in _bits(m[0]|m[1])]
for step in range(6):
    print(step,score(m),flush=True)
    z=min((score((m[0]^v,m[1]^v)),v) for v in [0]+vs+[i|j for i,j in combinations(vs,2)])
    if not z[1]:break
    m=tuple(i^z[1] for i in m)
print(m,score(m),optimize(d,a,m))
