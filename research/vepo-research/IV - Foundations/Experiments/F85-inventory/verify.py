from math import log2,log1p,log,ceil,sqrt
from collections import defaultdict
from random import Random
charged=0
def charge(n):
    global charged
    assert charged+n<=120000
    charged+=n

def h(x):
    return -x*log2(x)-(1-x)*log1p(-x)/log(2) if 0<x<1 else 0

rng=Random(85)
def trial(k,skew):
    n=k*k
    L=log2(k)
    D=log2(L)
    m=int(k/D)
    w=48
    charge(w*n)
    weights=[rng.randint(1,15) for _ in range(w)]
    if skew:weights[0]=sum(weights)*10**5
    p=[x/sum(weights) for x in weights]
    X=[[int(rng.random()<0.12) for _ in range(n)] for i in range(w)]
    def entropy(key):
        groups=defaultdict(float)
        for i,t in enumerate(key):groups[t]+=p[i]
        return -sum(v*log2(v) for v in groups.values())
    nodes=[]
    path=[[] for _ in p]
    stop=[None]*w
    def visit(W,left):
        charge(1)
        mass=sum(p[i] for i in W)
        if not W:return
        if mass<=1/sqrt(L):
            for i in W:
                if stop[i] is None:stop[i]=len(path[i])
        if len(left)==n-k:return
        j=rng.choice(sorted(left))
        C=[[],[]]
        for i in W:
            path[i].append(j)
            C[X[i][j]].append(i)
        nodes.append((mass*h(sum(p[i] for i in C[0])/mass),j))
        for t in C:visit(t,left-{j})
    visit(list(range(w)),set(range(n)))
    nodes.sort(reverse=True)
    J=set(i for a,i in nodes[:m])
    J.update(sorted(set(range(n))-J)[:m-len(J)])
    def outputs(J):return [tuple(row[i] for i in sorted(J)) for row in X]
    H0=entropy(outputs(J))
    assert sum(a for a,i in nodes if i in J)<=H0+1e-10
    for _ in range(k-m):
        charge(n)
        J.add(max(set(range(n))-J,key=lambda t:entropy(outputs(J|{t}))))
    x=outputs(J)
    H=entropy(x)
    cost=0
    charge(n)
    for i in range(n):
        marginal=entropy(outputs(J|{i}))-H
        assert marginal<=(H-H0)/(k-m)+1e-10
        cost+=marginal
    A=entropy([tuple(X[i][j] for j in a) for i,a in enumerate(path)])
    top=entropy([tuple(X[i][j] for j in a[:stop[i]]) for i,a in enumerate(path)])
    suffix=errors=slack=0
    lp=L-log2(max(H,1e-12)*k/(k-m))
    if lp<=0:lp=L/2
    gamma=D+1
    for a in set(x):
        I=[i for i in range(w) if x[i]==a]
        mass=sum(p[i] for i in I)
        charge(n)
        pred=[sum(p[i]*X[i][j] for i in I)>mass/2 for j in range(n)]
        penalty=gamma*max(0,1+log2(mass)/lp)
        for i in I:
            if stop[i] is None:continue
            misses=sum(pred[j]!=X[i][j] for j in path[i][stop[i]:])
            errors+=p[i]*penalty*misses
            slack+=p[i]*k*log2(1+2**(-penalty))
    assert A<=top+H+errors+slack+1e-10
    assert errors<=gamma*cost/lp+1e-10
    print(k,skew,round(A,8),round(H0,8),round(H,8),charged,flush=True)
for k in (6,8,10,12,14):
    for skew in (False,True):trial(k,skew)

for D in (8,12,16,24,40,80,160):
    # k=2^L. Use log-domain expressions for an upper bound on fixed
    # entropy and a lower bound on adaptive entropy, without constructing k.
    charge(1)
    L=2**D
    q=D*D/L
    d=ceil(log2(L*D))
    # exits per context floor(k/D), total gates <=2kL
    # each panel has b=k-d-floor(k/D) tests
    fixed=d+q*(L+log2(1/q)+log2(1/log(2)*2))
    adaptive=(1-2/D)*h(q)
    print("formula",D,round(adaptive*L/fixed,5),round(D-2*log2(D),5),charged)

