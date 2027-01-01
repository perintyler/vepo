from itertools import combinations,product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k

def connected(S,near):
    seen={next(iter(S))}
    while True:
        T={x for x in S if any(near(x,y) for y in seen)}
        if T<=seen:return len(seen)==len(S)
        seen|=T

def root(p):
    for x in p:
        for _ in p:x=p[x]
        if x!=0:return False
    return True

def diff(p,q):return sum(x!=y for x,y in zip(p,q))

for n in range(2,5):
    V=range(n)
    E=list(combinations(V,2))
    charge(n**(n-1))
    trees=[(0,)+p for p in product(V,repeat=n-1) if root((0,)+p)]
    masks=[{E.index(tuple(sorted((i,p[i])))) for i in V if i} for p in trees]
    fail=[0]*n
    for w in product(range(3),repeat=len(E)):
        charge(len(trees)+n)
        cost=[sum(w[i] for i in m) for m in masks]
        T={p for p,c in zip(trees,cost) if c==min(cost)}
        top=max(w[i] for i in masks[cost.index(min(cost))])
        blocks=[{i} for i in V]
        for i,(x,y) in enumerate(E):
            if w[i]<top:
                S=blocks[x]|blocks[y]
                for v in S:blocks[v]=S
        for k in range(1,n):
            near=lambda p,q:diff(p,q)<=k
            actual=connected(T,near)
            expected=all(connected({tuple(p[i] for i in sorted(B)) for p in T},near)
                         for B in set(map(frozenset,blocks)))
            assert actual==expected
            if k==1:
                assert actual==all(len({w[E.index(tuple(sorted((i,p[i]))))] for p in T})==1 for i in V if i)
            fail[k]+=int(not actual)
    print(n,3**len(E),fail[1:])

# General directed quotient. Every simple local transition graph on all
# three potential heads at each nonroot, pruning from every feasible start.
n=4
V=range(n)
I=range(1,n)
opts=[{0}]+[set(V)-{i} for i in I]
def graph(A,m):
    return {frozenset(e) for j,e in enumerate(combinations(sorted(A),2)) if m>>j&1}
def local(i,x,y):return x==y or frozenset((x,y)) in G[i]
def joint(p,q):return diff(p,q)==1 and all(local(i,p[i],q[i]) for i in I)
def reach(start,S,ok):
    H={start}
    while True:
        T={x for x in S if x not in H and any(ok(x,y) for y in H)}
        if not T:return H
        H|=T
def prune(p):
    A=opts[:]
    loops=0
    while True:
        loops+=1
        charge(1)
        B=[{0}]
        for i in I:
            R={0}
            for _ in V:R|={j for j in I if j!=i and A[j]&R}
            B.append(reach(p[i],A[i]&R,lambda x,y:local(i,x,y)))
        if B==A:return {q for q in trees if all(q[i] in B[i] for i in I)},loops
        A=B
mx=restricted=0
for pattern in product(range(8),repeat=3):
    G=[set()]+[graph(opts[i],pattern[i-1]) for i in I]
    for p in trees:
        H,loops=prune(p)
        assert H==reach(p,trees,joint)
        mx=max(mx,loops)
        restricted+=len(H)<len(trees)
print('quotient starts',512*len(trees),'restricted',restricted,'max passes',mx)
print('units including replay',2*units)
