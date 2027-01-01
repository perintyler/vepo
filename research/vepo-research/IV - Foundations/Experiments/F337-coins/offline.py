from itertools import product
from math import comb
from functools import cache
used=0
def charge(k=1):
    global used
    assert used+k<=875000
    used+=k
def C(m,q):
    return comb(m,q) if 0<=q<=m else 0
def params(k,m,r):
    a=[C(m,r-j) for j in range(k)]
    c=[comb(k-1,j)*b for j,b in enumerate(a)]
    d=max([0]+[b-(k-j)*(c[j-1] if j else 0)-(j+1)*(c[j+1] if j+1<k else 0) for j,b in enumerate(c)])
    necessary=all(j*(a[j-1]+a[j])%k==0 for j in range(1,k))
    sufficient=all((a[j-1]+a[j])%k==0 for j in range(1,k))
    return a,sum(c),d,necessary,sufficient

for k,m in ((2,1),(2,2),(3,1)):
    n=k+m
    N=1<<n
    K=1<<k
    for r in range(n):
        @cache
        def vectors(x,u):
            if u.bit_count()==1:
                v=[0]*K
                if u<K and x.bit_count()==r:
                    v[x%K]=1
                    v[(x|u)%K]=-1
                return {tuple(v)}
            opts=set()
            for i in range(n):
                if u>>i&1:
                    b=1<<i
                    a=vectors(x,u^b)
                    c=vectors(x|b,u^b)
                    charge(len(a)*len(c))
                    opts.update(tuple(p+q for p,q in zip(y,z)) for y in a for z in c)
            return opts
        opts=sorted(vectors(0,N-1))
        risks=[0]*len(opts)
        for sign in product((0,1),repeat=K):
            charge(len(opts))
            loss=[sum(t*u for t,u in zip(sign,o)) for o in opts]
            risks=[max(r,v-minloss) for minloss in [min(loss)] for r,v in zip(risks,loss)]
        a,total,d,nec,suf=params(k,m,r)
        if not d:assert nec==suf==(min(risks)*k==total*(k-1))
        print("tree",k,m,r,len(opts),min(risks),total*(k-1),k,d)

for k in range(2,7):
    # Start with negative signs at vertices lacking bit 0. Switch one pair.
    for h in (1<<j for j in range(1,k)):
        for z in range(1<<k):
            if z&(h|1):continue
            neg={x for x in range(1<<k) if not x&1}
            neg.remove(z|h)
            neg.add(z|1)
            for j in range(k):
                assigned=[]
                free=((1<<k)-1)^(h|1)
                for w in range(1<<k):
                    if w&~free:continue
                    charge()
                    # Query all except h and bit 0, then swap inspection at z.
                    b=1 if w==z else h
                    for x in (w,w|b):
                        if x.bit_count()==j:assigned.append((x,x|(1^h^b)))
                assert len(assigned)==comb(k-1,j)
                assert all(x in neg and y not in neg for x,y in assigned)
    print("swaps",k,used)
found={}
relaxed={}
for k in range(2,15):
    for m in range(1,45):
        for r in range((k+m-1)//2+1):
            charge(k)
            a,total,d,nec,suf=params(k,m,r)
            if d:continue
            if nec and not suf:
                found.setdefault(k,(m,r,a))
            if not suf:continue
            if a[0]%k:relaxed.setdefault(k,(m,r,a))
            weights=[]
            for j,count in enumerate(a):
                if not j:t=[(count+i)//k for i in range(k)]
                else:t=[(a[j-1]+count)//k-x for x in weights[-1]]
                assert min(t)>=0 and sum(t)==count and max(t)-min(t)<=1
                weights.append(t)
print("composite",found)
print("relaxed",relaxed)
print("units",used)

