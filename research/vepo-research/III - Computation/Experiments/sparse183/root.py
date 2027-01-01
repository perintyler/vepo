from functools import cache
from itertools import product
from collections import Counter
import random
C=Counter()
def step(k,n=1):
    assert C.total()+n<=5000000 and C['state']<399999
    C[k]+=n
def bits(x):
    while x:
        yield (x&-x).bit_length()-1
        x&=x-1
def priority(E,w,d,fee):
    left=set(range(len(E)))
    reached=set()
    while left:
        def order(i):
            x,y=E[i]
            z=(x in reached)+(y in reached)
            if z==2:return -1,0,-i
            if z==1:return min(w[x],w[y])+fee,1,-i
            return d[i],0,-i
        i=max(left,key=order)
        left.remove(i)
        x,y=E[i]
        a=tuple(set((x,y))-reached) or (min((x,y),key=lambda v:w[v]),)
        if (yield i,a):reached.update(a)
    yield None
def run(E,w,d,fee,live):
    ctrl=priority(E,w,d,fee)
    seen=set()
    rows=set()
    z=next(ctrl)
    money=files=0
    while z:
        step('query')
        i,a=z
        assert i not in rows and set(E[i])<=seen|set(a)
        rows.add(i)
        ok=(live>>i)&1
        if ok:
            money+=sum(w[v] for v in a)-(len(a)-1)*d[i]
            files+=len(a)
            seen.update(a)
        z=ctrl.send(ok)
    assert len(rows)==len(E)
    return money+fee*files,files
def mst(E,w,d,fee,L):
    source=len(w)
    parent=list(range(source+1))
    def find(i):
        while i!=parent[i]:i=parent[i]
        return i
    vertices=set()
    edges=[]
    cost=files=0
    for i in bits(L):
        x,y=sorted(E[i],key=lambda v:w[v])
        vertices.update([x,y])
        edges.extend([(w[x]+fee,1,x,y),(d[i],0,source,y)])
        cost+=w[x]+fee
        files+=1
    cost+=sum(w[v]+fee for v in vertices)
    for value,tag,a,b in sorted(edges,reverse=True):
        step('kruskal')
        a,b=find(a),find(b)
        if a==b:continue
        parent[a]=b
        cost-=value
        files+=1-tag
    assert all(find(v)==find(source) for v in vertices)
    return cost,files
def check(E,w,d,fee=0):
    assert all(0<=d[i]<=min(w[x],w[y]) for i,(x,y) in enumerate(E))
    @cache
    def best(L,V):
        step('state')
        if not L:return 0,0
        vals=[]
        for i in bits(L):
            step('branch')
            x,y=E[i]
            z,f=best(L^(1<<i),V|(1<<x)|(1<<y))
            vals.append((z+w[x]+w[y]-d[i]+2*fee,f+2))
            if V>>x&1:vals.append((z+w[y]+fee,f+1))
            if V>>y&1:vals.append((z+w[x]+fee,f+1))
        return min(vals)
    for L in range(1<<len(E)):
        x=run(E,w,d,fee,L)
        y=best(L,0)
        z=mst(E,w,d,fee,L)
        assert x==y==z,(E,w,d,fee,L,x,y,z)
        step('mask')
    best.cache_clear()
    return x
if __name__=='__main__':
    E=[(i,i+1) for i in range(4)]
    for t in (0,7,8,9):
        print('path',t,check(E,(10,10,1,10,10),(9,1,1,9),t))
    E=list(product(range(2),range(2,4)))
    count=0
    for w in product(range(3),repeat=4):
        for d in product(*(range(1+min(w[x],w[y])) for x,y in E)):
            count+=1
            check(E,w,d)
    print('square',count,C,flush=True)
    rng=random.Random(20261219)
    for _ in range(128):
        w=[rng.randrange(10) for i in range(6)]
        E=[(rng.randrange(3),rng.randrange(3,6)) for i in range(6)]
        d=[rng.randrange(1+min(w[x],w[y])) for x,y in E]
        check(E,w,d,rng.randrange(5))
    print(C)

