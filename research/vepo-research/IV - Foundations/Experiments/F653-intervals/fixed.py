from itertools import permutations,product,combinations
from functools import cache
from collections import Counter,defaultdict
from math import factorial
def quota(n,t):
    m=n-1
    return (4*n*factorial(n)+t*(2**m*(2**m+m)+2**m)+3*4**n+8**n+2*3**n)
units=sum(q*quota(n,t) for n,q,t in [(1,1,1),(2,2,2),(3,9,6),(4,97,16),(5,2,24)])
assert units<=999500,units
def masks(j):
    original=j
    while True:
        yield j
        if not j:return
        j=(j-1)&original
def game(y):
    n=len(y)-1
    @cache
    def v(a,b):
        if (b^a).bit_count()==1:return (0,0,0)
        d=0
        waves=0
        serial=n
        for x in masks(a^b):
            c=a|x
            if c==a or c==b:continue
            l,s,p=v(a,c)
            r,t,q=v(c,b)
            k=c.bit_count()
            z=l+r+(c==y[k])
            if z>d:d=z
        cost={}
        for x in masks(a^b):
            c=a|x
            if c==a or c==b:continue
            l,s,p=v(a,c)
            r,t,q=v(c,b)
            k=c.bit_count()
            if l+r+(c==y[k])==d:
                u,w=cost.get(k,(0,False))
                cost[k]=(max(u,s+t),w or c!=y[k])
        waves=sum(w for u,w in cost.values())
        serial=1+min(u for u,w in cost.values()) if waves else 0
        return d,serial,waves
    b=(1<<n)-1
    d,serial,wave=v(0,b)
    two=wave
    for batch in masks((1<<(n-1))-1):
        dp={0:(0,0)}
        for k in range(1,n+1):
            if k<n and not batch>>(k-1)&1:continue
            out={}
            for y0 in masks(b):
                if y0.bit_count()!=k:continue
                out[y0]=max((l+v(x,y0)[0]+int(k<n and y[k]==y0),s+v(x,y0)[2]) for x,(l,s) in dp.items() if x&y0==x)
            dp=out
        assert dp[b][0]==d
        two=min(two,batch.bit_count()+dp[b][1])
    return d,serial,two,wave
def brute(y):
    n=len(y)-1
    rows=[]
    for p in permutations(range(n)):
        w=[0]
        for i in p:w.append(w[-1]|(1<<i))
        rows.append((sum(a==b for a,b in zip(y,w))-2,tuple(w[1:-1])))
    d=max(rows)[0]
    X=tuple(x for l,x in rows if l==d)
    assert len(X)<={1:1,2:2,3:6,4:16,5:24}[n]
    def partition(A,M):
        g=defaultdict(list)
        for x in A:g[tuple(x[i] for i in range(n-1) if M>>i&1)].append(x)
        return [tuple(a) for a in g.values()]
    def batches():return masks((1<<(n-1))-1)
    @cache
    def panel(A):
        return min(m.bit_count() for m in batches() if len(partition(A,m))==len(A))
    @cache
    def serial(A):
        if len(A)==1:return 0
        return 1+min(max(map(serial,g)) for i in range(n-1) if len(g:=partition(A,1<<i))>1)
    two=min(m.bit_count()+max(map(panel,partition(X,m))) for m in batches())
    return d,serial(X),two,panel(X)
def run(y):
    a=game(y)
    assert brute(y)==a,(y,brute(y),a)
    return a
for n in range(1,5):
    T=Counter(run((0,*x,(1<<n)-1)) for x in product(*[[z for z in range(1<<n) if z.bit_count()==k] for k in range(1,n)]))
    print(n,sorted(T.items()))
for y in ((0,1,0,7,15),(0,0,3,28,0,31),(0,0,3,13,0,31)):
    print(y,run(y))
print("units",units)
