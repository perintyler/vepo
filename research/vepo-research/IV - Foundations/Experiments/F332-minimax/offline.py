from fractions import Fraction as Q
from itertools import product
from functools import cache
used=0
def charge(k=1):
    global used
    assert used+k<=850000
    used+=k
def endpoints(w,i):
    sign=[(-1)**((x&~i).bit_count()) for x in range(len(w))]
    def bound(t,s):
        return min(w[x] for x,a in enumerate(sign) if (x&i)==t and a==s)
    return tuple(tuple(v+u*s*bound(x&i,-s*u) for x,(v,s) in enumerate(zip(w,sign))) for u in (-1,1))
def add(a,b):
    return (a[0]+b[0],a[1]+b[1])
def slope(a):
    return a[1]-a[0]
def val(a,x):
    return a[0]+slope(a)*x
def cross(a,b):
    return Q(b[0]-a[0],slope(a)-slope(b))
def hull(lines,l,r):
    charge(len(lines))
    h=[]
    for a in sorted(set(lines),key=lambda a:(-slope(a),a[0])):
        if h and slope(h[-1][1])==slope(a):continue
        while h and val(a,h[-1][0])<=val(h[-1][1],h[-1][0]):
            h.pop()
        t=cross(h[-1][1],a) if h else l
        if t<r:h.append((t,a))
    assert h
    return h
def join(a,b):
    j=k=0
    yield add(a[0][1],b[0][1])
    while j+1<len(a) or k+1<len(b):
        t=min(a[j+1][0] if j+1<len(a) else 2,b[k+1][0] if k+1<len(b) else 2)
        j+=j+1<len(a) and a[j+1][0]==t
        k+=k+1<len(b) and b[k+1][0]==t
        yield add(a[j][1],b[k][1])
def run(f,w,i,prune=True):
    m=len(f)-1
    n=m.bit_length()
    lo,hi=endpoints(w,i)
    assert sum(lo)==sum(hi)==sum(w)
    def leaf(u,z):
        if f[z]==f[z|u]:return 0,0
        return lo[z]+lo[z|u],hi[z]+hi[z|u]
    def branches(u,z):
        while_mask=u
        while while_mask:
            j=while_mask&-while_mask
            while_mask^=j
            charge()
            yield (u^j,z),(u^j,z|j)
    calls=0
    def query(t):
        nonlocal calls
        calls+=1
        @cache
        def best(u,z):
            if u.bit_count()==1:
                p=leaf(u,z)
                return val(p,t),slope(p),slope(p)
            opts=[]
            for a,b in branches(u,z):
                opts.append(tuple(x+y for x,y in zip(best(*a),best(*b))))
            v,s,_=min(opts)
            return v,s,max(r for q,_,r in opts if q==v)
        return best(m,0)
    A=query(0)[0]
    B=query(1)[0]
    sec=B-A
    def regret(p):
        return p[0]-A,p[1]-B
    def brute():
        @cache
        def allways(u,z):
            if u.bit_count()==1:return {leaf(u,z)}
            return {add(x,y) for a,b in branches(u,z) for x in allways(*a) for y in allways(*b)}
        opts=list(map(regret,allways(m,0)))
        ans=min(map(max,opts))
        charge(len(opts)**2)
        for p,q in product(opts,repeat=2):
            if slope(p)>0>slope(q):
                ans=min(ans,val(p,Q(0))*Q(-slope(q),slope(p)-slope(q))+q[0]*Q(slope(p),slope(p)-slope(q)))
        return ans
    L,R=Q(0),Q(1)
    dp={}
    for k in range(1,n+1):
        nextdp={}
        for u in range(1,m+1):
            if u.bit_count()!=k:continue
            z=m^u
            while True:
                if k==1: h=[(L,leaf(u,z))]
                else:h=hull([line for a,b in branches(u,z) for line in join(dp[a],dp[b])],L,R)
                nextdp[u,z]=h
                if z==0:break
                z=(z-1)&~u
        dp=nextdp
        if not prune or k==n: continue
        while True:
            cuts=sorted(t for h in dp.values() for t,a in h[1:])
            if len(cuts)<=len(dp):break
            mid=cuts[len(cuts)//2]
            v,a,b=query(mid)
            if a<=sec<=b:
                # root has two active lines straddling the chord slope
                root=[(0,(v-s*mid,v+s*(1-mid))) for s in (a,b)]
                break
            if a>sec:L=mid
            else:R=mid
            for key,h in dp.items():
                dp[key]=hull([p for t,p in h],L,R)
        if len(cuts)>len(dp):break
    else:root=dp[m,0]
    points=[regret(p) for t,p in root]
    vals=[max(p) for p in points if slope(p)==0]
    for p,q in product(points,repeat=2):
        if slope(p)>0>slope(q):
            t=cross(p,q)
            if L<=t<=R and val(p,t)==min(val(z,t) for z in points):
                vals.append(val(p,t))
    assert vals and min(vals)==max(vals)
    ans=vals[0]
    if n<=3:assert ans==brute()
    return ans,calls
def funcs(n,y=()):
    x=len(y)
    if x==1<<n:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(n) if x>>j&1):
        yield from funcs(n,y+(0,))
    yield from funcs(n,y+(1,))


for n in (2,3,6):
    N=1<<n
    cases=pos=peak=0
    fs=funcs(n) if n<=3 else [tuple(int((x&31).bit_count()>=3 or x==35) for x in range(64))]
    for f in fs:
        for i in (1<<j for j in range(n)):
            for w in ([1]*N,[1+(x*x+7*x+4)%17 for x in range(N)]):
                v,c=run(f,w,i)
                if n==6:
                    assert v==run(f,w,i,False)[0]
                    print("rare",i,w[0],Q(v,sum(w)),c)
                cases+=1
                pos+=int(v>0)
                peak=max(peak,c)
    print(n,cases,pos,peak)
print("units",used)

