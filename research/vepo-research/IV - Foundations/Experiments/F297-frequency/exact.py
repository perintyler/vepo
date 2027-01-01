from functools import cache
from fractions import Fraction
from math import log2
cost=0
def tick(n):
    global cost
    assert cost+n<=500000
    cost+=n
@cache
def functions(n):
    if n==0:return (0,1)
    return tuple(a|(b<<(1<<(n-1))) for a in functions(n-1) for b in functions(n-1) if a&b==a)
@cache
def solve(n,f):
    N=1<<n
    if f in (0,(1<<N)-1):return (0,0,0)
    tick(1+n+N)
    values=[f>>x&1 for x in range(N)]
    terms=values.copy()
    for i in range(n):
        for x in range(N):
            if x>>i&1:terms[x]-=terms[x^1<<i]
    support=[x for x,t in enumerate(terms) if t]
    opts=[];r=len(support)
    for i in range(n):
        freq=sum(x>>i&1 for x in support)
        if not freq:continue
        a=sum(values[x]<<j for j,x in enumerate(x for x in range(N) if not x>>i&1))
        b=sum(values[x]<<j for j,x in enumerate(x for x in range(N) if x>>i&1))
        infl=(b^a).bit_count()
        two=tuple(N+u+v for u,v in zip(solve(n-1,a),solve(n-1,b)))
        opts.append((freq,infl,two,i))
    u=min(t[0] for _,_,t,_ in opts)
    v=max(t[1] for a,b,t,i in opts if a==max(o[0] for o in opts))
    z=max(t[2] for a,b,t,i in opts if b==max(o[1] for o in opts))
    if n==5:
        minfreq.append((Fraction(max(a for a,b,t,i in opts),r),f,r,support))
        for index,L in enumerate((v,z)):
            gap[index].append((Fraction(L,u),f,r,u,L,opts))
            forced=[t[0] for a,b,t,i in opts if (a,b)[index]==max(o[index] for o in opts)]
            if min(forced)>u:wrong[index].append((Fraction(min(forced),u),f,r,u,opts))
        ratio.append((v/log2(r+1)/N,f,r))
    return u,v,z
minfreq=[];ratio=[];gap=[[],[]];wrong=[[],[]]
for f in functions(5):solve(5,f)
print('total',len(minfreq),cost)
print('minfreq',min(minfreq))
print('ratio',max(ratio))
for j in range(2):
    print('gap',j,max(gap[j]))
    print('wrong',j,len(wrong[j]),max(wrong[j],default=None))
