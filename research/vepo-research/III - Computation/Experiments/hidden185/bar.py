from collections import Counter
from functools import cache
from itertools import product
import random
C=Counter()
def step(k,n=1):
    assert C.total()+n<=5000000 and C['state']<399999
    C[k]+=n
def bits(x):
    while x:
        yield (x&-x).bit_length()-1
        x&=x-1
def curve(E,w,d,L):
    peak={}
    m={}
    for i in bits(L):
        a,b=E[i]
        m[i]=min(w[a],w[b])
        for x in (a,b):peak[x]=max(d[i],peak.get(x,0))
    par={x:x for x in peak}
    def find(x):
        while x!=par[x]:x=par[x]
        return x
    base=sum(m.values())+sum(w[x] for x in peak)
    drops=[]
    for i in sorted(m,key=m.get,reverse=True):
        step('merge')
        x,y=map(find,E[i])
        if x==y:continue
        span=min(peak[x],peak[y])-m[i]
        if span>0:drops.append(span)
        base-=m[i]
        par[y]=x
        peak[x]=max(peak[x],peak.pop(y))
    return len(peak),base-sum(peak.values()),sorted(drops,reverse=True)
def ordered(E,w,d):
    @cache
    def rec(L,V):
        step('state')
        if not L:return {0:0}
        ans={}
        for i in bits(L):
            step('branch')
            x,y=E[i]
            a,b=(V>>x)&1,(V>>y)&1
            z=w[x]+w[y]-d[i] if not (a or b) else min(w[x] if b else 10**6,w[y] if a else 10**6)
            for f,cost in rec(L^(1<<i),V|(1<<x)|(1<<y)).items():
                k=f+int(not (a or b))
                ans[k]=min(z+cost,ans.get(k,10**6))
        return ans
    return rec
def test(E,w,d):
    rec=ordered(E,w,d)
    for L in range(1<<len(E)):
        f=rec(L,0)
        c,z,r=curve(E,w,d,L)
        assert min(f)==c
        for s in range(len(E)+1):
            step('compare')
            assert z-sum(r[:s])==min(v for k,v in f.items() if k<=c+s),(E,w,d,L,f,c,z,r)
    rec.cache_clear()
E=[(0,1),(2,3),(4,5),(0,6),(2,6),(0,7),(2,7),(0,8),(4,8)]
w=[10]*6+[8,1,4]
d=[10,9,8]+[0]*6
T=[511,511-16,511-4]
def witness(L,choice):
    fixed=[0,choice]
    rest=set(range(9))
    V=set()
    seeds=set()
    money=0
    while rest:
        step('visit')
        front=[i for i in rest if len(V.intersection(E[i]))==1]
        if fixed:i=fixed.pop(0)
        elif front:i=max(front,key=lambda i:min(w[x] for x in E[i]))
        else:i=min(rest)
        rest.remove(i)
        a=set(E[i])-V
        if L>>i&1:
            if len(a)==2:seeds.add(i)
            money+=sum(w[x] for x in a)-d[i] if len(a)==2 else sum(w[x] for x in a) if a else min(w[x] for x in E[i])
            V.update(a)
    return seeds,money
if __name__=='__main__':
    test(E,w,d)
    for L in range(512):
        c,z,r=curve(E,w,d,L)
        for target in (1,2):
            seeds,cost=witness(L,target)
            assert len(seeds)<=c+1
            if L in T:
                print(L,c,z,r,target,sorted(seeds),cost)
                if target==(2 if L==511 else 1):assert cost==z-sum(r[:1])
    print('witness',C,flush=True)
    rng=random.Random(20261219)
    for i in range(192):
        W=[rng.randrange(9) for _ in range(6)]
        G=[(rng.randrange(3),rng.randrange(3,6)) for _ in range(6)]
        D=[rng.randrange(1+min(W[x],W[y])) for x,y in G]
        test(G,W,D)
    print(C)

