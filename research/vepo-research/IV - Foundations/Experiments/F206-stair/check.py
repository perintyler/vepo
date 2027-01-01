from itertools import combinations_with_replacement,permutations
from math import comb
from collections import Counter
ops=0
def step():
    global ops
    assert ops<900000
    ops+=1
def load(m):
    return sum(i-x for i,x in enumerate(m))
def shrink(M,hits):
    rows={r for r,c in hits}
    cols={c for r,c in hits}
    return tuple(x-sum(j<x for j in cols) for i,x in enumerate(M) if i not in rows)
for g in range(4,181):
    step()
    h=(g+1)//2
    k=g-h-1
    n=g+k
    p=list(range(n))
    for t in range(k):
        p[g+t],p[t+1]=p[t+1],p[g+t]
    m=[max(0,i+1-g) for i in range(n)]
    M=[max(0,i+1-h) for i in range(n)]
    assert all(x<=j for x,j in zip(m,p))
    hits=[(i,j) for i,j in enumerate(p) if j<M[i]]
    assert len(hits)==k and g-shrink(M,hits)[g-1]==g-1
print('max gap obstruction',ops,flush=True)
for n in range(1,9):
    boards=responses=0
    worst=1
    for m in combinations_with_replacement(range(n),n):
        if any(x>i for i,x in enumerate(m)):continue
        step()
        boards+=1
        H=load(m)
        if not H:continue
        edges={(i,j) for i,x in enumerate(m) for j in range(x,i)}
        a=0
        mid=[]
        ends=[]
        while a<n:
            b=a+1
            while b<n and m[b]<=a:b+=1
            if b-a>1:mid.append((len(ends)%2,(a+b)//2))
            ends.append(b)
            a=b
        def batch(C):
            Q={(i,j) for i,j in edges if any(j<c<=i for c in C)}
            assert all(sum(j<c<=i for c in C)<=1 for i,j in edges)
            return Q
        candidates=[ends[:-1],*[ [x for tag,x in mid if tag==r] for r in range(2)]]
        C=max(candidates,key=lambda C:len(batch(C)))
        Q=batch(C)
        q=len(Q)
        worst=min(worst,q/H)
        assert q*5>=H
        M=[max([x]+[c for c in C if c<=i]) for i,x in enumerate(m)]
        assert Q=={(i,j) for i in range(n) for j in range(m[i],M[i])}
        def visit(i,P,used):
            global responses
            if i==n:
                step()
                reduced=shrink(M,P)
                if any(x>j for j,x in enumerate(reduced)):return
                responses+=1
                times=Counter(M[x] for x,y in P)
                assert load(reduced)==H-q-sum(comb(h,2) for h in times.values())
                return
            visit(i+1,P,used)
            for j in range(m[i],M[i]):
                if j not in used:visit(i+1,P+[(i,j)],used|{j})
        visit(0,[],set())
    print('boards',n,boards,responses,worst,ops,flush=True)
for n in range(1,10):
    for p in permutations(range(n)):
        step()
        H=sum(max(i-j,0) for i,j in enumerate(p))
        for b in range(1,n+1):
            assert b*sum(j-i>=b for i,j in enumerate(p))<=H
    print('displacement',n,ops,flush=True)
