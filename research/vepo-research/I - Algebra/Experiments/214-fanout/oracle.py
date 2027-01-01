from fanout import Deadlines, replicated, hub
from onlinevotes import compile_stream
from oblivious import distribution,grants
from itertools import product,combinations
from math import factorial
from progress import _bits
cases=probes=events=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        ideals=[x for x in range(1<<n) if all(not d[j]&~x for j in _bits(x))]
        for teams in product(range(n),repeat=n):
            if tuple(dict.fromkeys(teams))!=tuple(range(max(teams)+1)):continue
            cases+=1
            z=Deadlines(d,teams,range(n))
            forced=set()
            for x in ideals:
                fresh=z.labels(x)
                for j,r in enumerate(teams):
                    if x>>j&1:continue
                    legal=(x|1<<j) in ideals
                    assert z.permits(j,x&z.masks[r],fresh)==legal
                    options=[{z.message(ch,y&z.masks[ch[0]]) for y in ideals if not y&~x} for ch in z.checks[j]]
                    for ms in product(*options):
                        assert legal or not z.permits(j,x&z.masks[r],dict(zip(z.checks[j],ms)))
                        probes+=1
                    if legal:continue
                    for i,a in enumerate(teams):
                        if a==r or x&z.masks[a]!=((1<<i)-1)&z.masks[a]:continue
                        y=x|(1<<i)
                        if y in ideals and y|1<<j in ideals:forced.add((i,r))
            assert z.triggers==forced
            changes=z.changes(range(n))
            cost=z.counts()
            assert {i for i,r in changes}=={i for i,r in forced}
            assert cost.directed==len(changes)
            assert cost.directed**2<=n*cost.monotone_lower**2
print(cases,probes)
for n in range(1,5):
    r=n
    d,a=replicated(n,r)
    base=Deadlines(d,a,range(len(d)))
    static=causal=0
    for path,weight in distribution(n):
        stream=compile_stream(d,base)
        s=0
        for i in path+tuple(range(2*n,len(d))):
            assert not d[i]&~(s|1<<i)
            causal+=weight*len(stream.step(i))
            t=s|1<<i
            if i<2*n:
                static+=weight*(r*(grants(n,s)!=grants(n,t))+(i>=n))
            if i==3*n:static+=weight*(1+r)
            if i==3*n+1:static+=weight*r
            s=t
            events+=1
    denom=n*factorial(n)**2
    assert 2*static==denom*(2*(n+1+2*r)+r*(n+1))
    assert causal*n==denom*(n*(n+1+2*r)+r*(2*n-1))
    print(n,denom,static,causal)
print(events)
m=2
d,teams=hub(m,1)
ideals=[x for x in range(1<<len(d)) if all(not d[i]&~x for i in _bits(x))]
def msgs(x):
    z=x>>m&1
    w=x>>(3*m+1)&1
    return [w,z*w]+[(x>>i&1)*(x>>(2*m+1+i)&1)*(1-(x>>(m+1+i)&1)) for i in range(m)]
checked=0
for x in ideals:
    if x>>(3*m+2):continue
    need=d[-1]^(1<<(3*m+2))
    def permits(ms):return ms[0] and (ms[1] or all(ms[2:]))
    assert permits(msgs(x))==(not need&~x)
    past=[msgs(y) for y in ideals if not y&~x]
    for ms in product(*(set(o) for o in zip(*past))):
        assert not permits(ms) or not need&~x
        checked+=1
print(checked)
