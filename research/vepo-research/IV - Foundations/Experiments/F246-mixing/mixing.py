from itertools import combinations, permutations, product
from random import Random
from math import factorial
rng=Random(246)
count=0
def tick(n=1):
    global count
    assert count+n<=550000
    count+=n

def closure(arcs):
    for i in range(len(arcs)):
        bit=1<<i
        for j,r in enumerate(arcs):
            if r&bit:arcs[j]|=arcs[i]

def audit(m,h,rules,truth):
    tick()
    N=m*h
    def var(x,k):return 2*(x*h+k-1)
    a=[1<<i for i in range(2*N)]
    labels=[]
    def edge(i,j,tag=False):
        a[i]|=1<<j
        a[j^1]|=1<<(i^1)
        if tag:labels.extend(((i,j),(j^1,i^1)))
    for i in range(m):
        for k in range(1,h):edge(var(i,k),var(i,k+1))
    gaps=[[0]*m for _ in range(h+1)]
    reduced={}
    for mode,x,y,k in rules:
        key=mode,x,y
        choose=max if mode in (0,3) else min
        reduced[key]=choose(k,reduced.get(key,k))
    for (mode,x,y),k in reduced.items():
        if mode==0: # x not first
            for j in range(1,k+1):edge(var(x,j),var(y,j),j==k)
            for g in range(k):gaps[g][x]|=1<<y
        if mode==1: # x not last
            for j in range(k,h+1):edge(var(y,j),var(x,j),j==k)
            for g in range(k,h+1):gaps[g][y]|=1<<x
        if mode==2:edge(var(x,k)^1,var(y,k),True)
        if mode==3:edge(var(x,k),var(y,k)^1,True)
    for g,G in enumerate(gaps):
        closure(G)
        for x,r in enumerate(G):
            if r>>x&1:
                if g==0:edge(var(x,1),var(x,1)^1)
                elif g==h:edge(var(x,h)^1,var(x,h))
                else:edge(var(x,g+1),var(x,g))
    closure(a)
    def reach(i,j):return (a[i]>>j)&1
    if any(reach(i,i^1) and reach(i^1,i) for i in range(0,2*N,2)):return -1
    groups={}
    for i in range(2*N):
        if not reach(i,i^1) and not reach(i^1,i):
            groups.setdefault(a[i],[]).append(i)
    critical={k:vs for k,vs in groups.items() if len(vs)>1}
    assert len(labels)<=12*(m*(m-1)//2)
    for k,vs in critical.items():
        assert any(a[i]==a[j]==k for i,j in labels)
        assert len({i//(2*h) for i in vs})>=2
    if truth:
        tick((h+1)**m)
        signatures={}
        for q in product(range(h+1),repeat=m):
            mask=sum(1<<(var(i,k)+(q[i]>=k)) for i in range(m) for k in range(1,h+1))
            if all(not (a[i]&~mask) for i in range(2*N) if mask>>i&1):
                signatures[q]=tuple(bool(mask>>vs[0]&1) for vs in critical.values())
        assert signatures
        actual=0
        left=set(signatures)
        while left:
            actual+=1
            todo=[left.pop()]
            for q in todo:
                for i in range(m):
                    for d in (-1,1):
                        z=q[:i]+(q[i]+d,)+q[i+1:]
                        if z in left:
                            left.remove(z)
                            todo.append(z)
        assert actual==len(set(signatures.values()))<=(h+1)**(m/2)+1e-8
    return len(critical)//2

for m,h,reps,truth in [(2,10,800,True),(3,4,1000,True),(4,3,500,True),(6,16,120,False),(8,24,35,False)]:
    rules=[(d,i,j,k) for d in range(4) for i in range(m) for j in range(m)
           if i!=j and (d<2 or i<j) for k in range(1,h+1)]
    values=[audit(m,h,rng.sample(rules,rng.randint(2,5*m)),truth) for _ in range(reps)]
    print(m,h,len(values),sum(x>=0 for x in values),sum(x>0 for x in values),max(values))

for m,h in [(2,2),(4,2),(4,4),(6,2)]:
    left=set()
    tick(factorial(m+h))
    for w in permutations(range(m+h)):
        if sorted(w.index(t) for t in range(m,m+h))!=[w.index(t) for t in range(m,m+h)]:continue
        if all((w.index(x)<i)==(w.index(x+1)<i)
               for x in range(0,m,2) for t in range(m,m+h,2)
               for i in range(w.index(t)+1,w.index(t+1)+1)):left.add(w)
    size=len(left)
    comps=0
    while left:
        comps+=1
        todo=[left.pop()]
        for w in todo:
            for i in range(m+h-1):
                q=w[:i]+(w[i+1],w[i])+w[i+2:]
                if q in left:
                    left.remove(q)
                    todo.append(q)
    print('four',m,h,size,comps)
    assert comps==(h//2+1)**(m//2)
print('cases',count)
