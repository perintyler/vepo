from itertools import combinations,permutations,product
from random import Random
from collections import Counter
rng=Random(245)
cost=0

def parts(nodes,adj):
    unseen=set(nodes)
    ans={}
    while unseen:
        seed=unseen.pop()
        todo=[seed]
        for x in todo:
            ans[x]=seed
            for y in adj(x):
                if y in unseen:
                    unseen.remove(y)
                    todo.append(y)
    return ans

def check(n,h,trials):
    global cost
    v=tuple(range(n))
    piv=tuple(range(n,n+h))
    orders=[w for w in permutations(v+piv) if tuple(x for x in w if x>=n)==piv]
    cuts=list(product(range(h+1),repeat=n))
    edges=[(a,b) for a in v for b in v if a!=b]
    rules=[(a,b,t-n+1,d) for a,b in edges for t in piv for d in (0,1)]
    rules.extend((a,b,t-n+1,d) for a,b in combinations(v,2) for t in piv for d in (2,3))
    def encode(w):
        return tuple(sum(w.index(t)<w.index(i) for t in piv) for i in v)
    def neighbors(w):
        for i in range(len(w)-1):yield w[:i]+(w[i+1],w[i])+w[i+2:]
    def flips(q):
        for i in v:
            for j in (-1,1):yield q[:i]+(q[i]+j,)+q[i+1:]
    stats=Counter()
    for _ in range(trials):
        budget=len(orders)+len(cuts)
        assert cost+budget<=650000
        cost+=budget
        pairs=rng.sample(edges,rng.randrange(3))
        pattern=rng.sample(rules,rng.randrange(1,min(16,len(rules))+1))
        def safe(w):
            if any(w.index(a)>w.index(b) for a,b in pairs):return False
            for a,b,j,d in pattern:
                x,y,t=map(w.index,(a,b,piv[j-1]))
                if (x<min(y,t),x>max(y,t),t<min(x,y),t>max(x,y))[d]:return False
            return True
        real=parts(filter(safe,orders),neighbors)
        graphs=[set(pairs) for _ in range(h+1)]
        for a,b,j,d in pattern:
            if d==0:
                for g in range(j):graphs[g].add((b,a))
            if d==1:
                for g in range(j,h+1):graphs[g].add((a,b))
        cyclic=set()
        for g,G in enumerate(graphs):
            closure=G.copy()
            for m in v:
                closure.update({(a,b) for a,y in closure for x,b in closure if x==y==m})
            cyclic.update((a,g) for a,b in closure if a==b)
        def sat(q):
            if any((i,q[i]) in cyclic for i in v):return False
            for k in range(1,h+1):
                if any(q[b]<k<=q[a] for a,b in pairs):return False
                for a,b,j,d in pattern:
                    if d==0 and k<=j and q[a]<k<=q[b]:return False
                    if d==1 and k>=j and q[b]<k<=q[a]:return False
                    if d==2 and j==k and min(q[a],q[b])>=k:return False
                    if d==3 and j==k and max(q[a],q[b])<k:return False
            return True
        pred=parts(filter(sat,cuts),flips)
        assert {encode(w) for w in real}==set(pred)
        relation={(comp,pred[encode(w)]) for w,comp in real.items()}
        assert len(set(real.values()))==len(relation)==len(set(pred.values()))
        stats[len(relation)]+=1
    print(n,h,sorted(stats.items()))

for args in [(2,3,1800),(3,2,1400),(3,3,680),(4,2,210),(4,3,50)]:
    check(*args)
print(cost)
