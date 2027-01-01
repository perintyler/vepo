from tolls import conflicts,respond,ranges
from localchoice import Window
from itertools import product,combinations
from crosscost import alternatives,dot
from random import Random
rng=Random(267)
tests=cases=0
for n in (3,4,5,6):
    for _ in range(50):
        edges=[(i,j) for j in range(n) for i in range(-1,j) if i+1==j or rng.random()<.4]
        m={e:rng.randrange(4) for e in edges}
        w=Window(-1,n-1,0,frozenset(edges))
        options=list(alternatives(w,m))
        toll={e:rng.randrange(-4,5) for e in edges}
        prices={p:sum(toll[e] for e in zip(p,p[1:])) for p,_ in options}
        def elementary(p,q):
            both=sorted(set(p)&set(q))
            return sum(p[p.index(a):p.index(b)]!=q[q.index(a):q.index(b)] for a,b in zip(both,both[1:]))==1
        diffs=[abs(prices[p]-prices[q]) for p,q in combinations(prices,2) if elementary(p,q)]
        tests+=len(prices)*(len(prices)-1)//2
        assert ranges(w,toll)==(max(prices.values())-min(prices.values()),max(diffs,default=0))
        cases+=1
print('ranges',cases,tests)
graphs=0
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for bits in range(1<<len(pairs)):
        g=[0]*n
        m={}
        vs=[{} for _ in range(n)]
        for k,(a,b) in enumerate(pairs):
            m[3*k-1,3*k]=1<<(2*k)
            m[3*k-1,3*k+1]=1<<(2*k+1)
            m[3*k,3*k+2]=m[3*k+1,3*k+2]=0
            if bits>>k&1:
                vs[a][2*k]=1
                vs[b][2*k+1]=1
                g[a]|=1<<b
                g[b]|=1<<a
        w=Window(-1,len(pairs)*3-1,1<<len(pairs),frozenset(m))
        assert conflicts(vs,w,m)[2]==g
        tests+=n*(n-1)//2
        graphs+=1
print('graphs',graphs,tests)
# All sender subsets with low variation on a fixed receiver.
m={(-1,0):1,(-1,1):0,(0,2):0,(1,2):0,(2,3):2,(2,4):0,(3,5):0,(4,5):0}
w=Window(-1,5,4,frozenset(m))
opts=list(alternatives(w,m))
send=[{0:a,1:b} for a,b in product(range(3),repeat=2)]
adj=conflicts(send,w,m)[2]
sets=0
for s in range(1,1<<len(send)):
    X=[v for i,v in enumerate(send) if s>>i&1]
    ok=all(not s&z for i,z in enumerate(adj) if s>>i&1)
    valid=True
    for a,b in product(range(-2,3),repeat=2):
        private=dict.fromkeys(m,0)
        private[-1,0]=a
        private[2,3]=b
        response=respond(w,m,X,private)
        common={p for p,_ in opts}
        for x in X:
            values={p:dot(x,y)+sum(private[e] for e in zip(p,p[1:])) for p,y in opts}
            common&={p for p,c in values.items() if c==min(values.values())}
            tests+=len(opts)
        if ok:assert response in common
        valid &= bool(common)
    assert ok==valid
    sets+=1
assert tests<=2000000
print('sets',sets,tests)
