from functools import cache
from collections import Counter
from itertools import chain
work=nodes=0

def parts(n,p=()):
    if len(p)==n: yield p
    else:
        for v in range(max(p,default=-1)+2): yield from parts(n,p+(v,))

def fixed(live,bundles):
    n=len(bundles).bit_length()
    wanted=sum(m<<(n*i) for i,m in enumerate(live))
    covers=[sum(q<<(n*i) for i,m in enumerate(live) if not q&~m) for q in bundles]
    options=[[c for c in covers if c>>j&1] for j in range(len(live)*n)]
    @cache
    def cost(rem):
        global nodes
        nodes+=1
        if nodes>200000: raise OverflowError
        if not rem: return 0
        j=min((j for j in range(rem.bit_length()) if rem>>j&1),key=lambda j:len(options[j]))
        return 1+min(cost(rem&~c) for c in options[j])
    return cost(wanted)

def direct(live,bundles,colors):
    def project(q):
        a={}
        for i,m in enumerate(live):
            out=colors[i] if q&~m else -1
            a[out]=a.get(out,0)|(1<<i)
        return sorted(a.items(),key=lambda p:-p[1].bit_count())
    probes=[(q,project(q)) for q in reversed(bundles)]
    @cache
    def ok(mask,have,t):
        global work
        if mask.bit_count()==1:
            return have is None or t>0 or have==live[mask.bit_length()-1]
        if t==0: return False
        for q,a in probes:
            work+=1
            if work>3000000: raise OverflowError
            for out,s in a:
                child=mask&s
                if not child: continue
                held=have|q if have is not None and out==-1 else have
                if child==mask and held==have: break
                if not ok(child,held,t-1): break
            else: return True
        return False
    def minimum(mask,held):
        return next(t for t in range(7) if ok(mask,held,t))
    return minimum((1<<len(colors))-1,None),minimum((1<<len(live))-1,0)

def check(g,d):
    n=g*d
    full=(1<<n)-1
    live=[(full^(((1<<d)-1)<<(i//d*d)))|(1<<i) for i in range(n)]+[full]
    bundles=range(1,1<<n)
    f=fixed(live,bundles)
    print('case',g,d,'fixed',f)
    counts=Counter()
    for colors in parts(n):
        a,b=direct(live,bundles,colors)
        counts[len(set(colors)),a,b]+=1
        assert b==a+1 and b<=f
        assert (b==2)==(len(set(colors))>=n-1)
        if colors in [(0,)*n,tuple(i//d for i in range(n)),tuple(i%d for i in range(n)),tuple(range(n))]:
            print('projection',colors,a,b)
        if colors==tuple(i%d for i in range(n)): assert b==g.bit_length()+1
    print('histogram',sorted(counts.items()))
    print('cumulative',work,nodes)
for g,d in [(1,3),(2,2),(2,3)]: check(g,d)
