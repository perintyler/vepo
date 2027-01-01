from itertools import combinations
from math import comb
def cases(n,f):
    for k in range(f+2):
        for r in combinations(range(n),k):
            yield sum(1<<i for i in r)
            if n>5 and k<=f:break
def cost(n,f):
    H=(n-1)*sum(comb(n,i) for i in range(f+1))
    return 10000+H*comb(n,2)+(1<<(n-1))*(H+(H+n+5)*len(list(cases(n,f))))
units=cost(5,1)+cost(7,2)+10000
assert units<=750000,units
for n,f in [(5,1),(7,2)]:
    pairs=list(combinations(range(n),2))
    def incident(t):
        return sum(1<<i for i,(a,b) in enumerate(pairs) if (1<<a|1<<b)&t)
    def pred(t):
        return sum(1<<i for i,(a,b) in enumerate(pairs) if ((t>>a)^(t>>b))&1)
    H=[(s,~incident(s),pred((1<<gap)-1)) for s in range(1<<n)
       if s.bit_count()<=f for gap in range(1,n)]
    panels={r:incident(r) for r in cases(n,f)}
    w={}
    for t in range(1<<(n-1)):
        full=pred(t)
        ss=[s for s,h,p in H if not (full^p)&h]
        if not ss:continue
        j=sum(1<<i for i in range(n) if len({(s>>i)&1 for s in ss})>1)
        win=set()
        for r,q in panels.items():
            products={(h&~q,h&p&~q) for s,h,p in H if not (full^p)&h&q}
            assert (len(products)==1)==(r.bit_count()>f and not j&~r)
            if len(products)==1:win.add(r)
        w[t]=j,win
    k=f+1
    static=max(sum(r in wins for j,wins in w.values()) for r in panels)
    adaptive=[]
    for i in range(n):
        classes={}
        for t in w:classes.setdefault(pred(t)&incident(1<<i),[]).append(t)
        a=sum(max(sum(r in w[t][1] for t in ts) for r in panels if r>>i&1)
              for ts in classes.values())
        b=sum(j.bit_count()<k or (j.bit_count()==k and j>>i&1) for j,wins in w.values())
        assert a==b
        adaptive.append(a)
    print(n,f,len(w),static,adaptive)
print("units",units)
