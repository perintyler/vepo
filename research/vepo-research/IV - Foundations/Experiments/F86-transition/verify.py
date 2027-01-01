from math import log,log1p,log2,expm1,exp,sqrt,comb
from random import Random
from itertools import combinations
from collections import Counter

charged=0
def charge(n):
    global charged
    assert charged+n<=120000
    charged+=n
def h(x):
    return (-x*log(x)-(1-x)*log1p(-x))/log(2) if 0<x<1 else 0
def check(D,lam):
    L=2**D
    Z=lam*L
    lo,hi=0,1/D
    charge(420)
    for j in range(300):
        g=(lo+hi)/2
        if log1p(2**(-g*Z))/log(2)>g*D:lo=g
        else:hi=g
    T=max(1/(L+lam),g)
    u=1/(1+2**(g*Z))
    assert abs(h(u)/(D+Z*u)/g-1)<1e-8
    rho=min(1,sqrt(D/lam))
    def ratio(p):
        v=h(p)
        return v/(D-L*expm1(-rho*lam*p)+(1-rho)*lam*v)
    observed=max(ratio(2**(-i)) for i in range(1,121))
    return round(observed/T,6)
for D in [5,10,20,40,70]:
    L=2**D
    print(D,[check(D,t) for t in (1/L,D/L,1,D/2,D,2*D,sqrt(L*D),L,2*L)],charged,flush=True)

rng=Random(86)
def H(keys,p):
    c=Counter()
    for x,v in zip(keys,p):c[x]+=v
    return sum(-v*log2(v) for v in c.values())
def trial(a):
    n,k=9,5
    X=[[rng.randrange(2) for j in range(n)] for i in range(24)]
    w=[rng.randrange(1,20) for _ in X]
    w[0]*=10**a
    p=[v/sum(w) for v in w]
    tau=0.12
    nodes=[]
    record=[[] for _ in X]
    stop=[None]*len(X)
    def tree(I,available):
        charge(1)
        mass=sum(p[i] for i in I)
        if not I:return
        if mass<=tau:
            for i in I:
                if stop[i] is None:stop[i]=len(record[i])
        if len(available)==n-k:return
        t=rng.choice(sorted(available))
        bit=sum(p[i] for i in I if X[i][t])
        maj=bit>mass/2
        nodes.append((mass*h(bit/mass),t))
        for i in I: record[i].append((t,X[i][t]!=maj))
        for b in (0,1):tree([i for i in I if X[i][t]==b],available-{t})
    tree(list(range(len(X))),set(range(n)))
    nodes.sort(reverse=True)
    J={nodes[0][1]}
    def keys(J):return [tuple(row[j] for j in sorted(J)) for row in X]
    for _ in range(2):
        charge(n)
        J.add(max(set(range(n))-J,key=lambda j:H(keys(J|{j}),p)))
    atoms=keys(J)
    diff=bad=0
    errors=[]
    maxmiss=0
    for i,atom in enumerate(atoms):
        charge(n)
        I=[j for j in range(len(X)) if atoms[j]==atom]
        mass=sum(p[j] for j in I)
        diff+=p[i]*any(e and t not in J for t,e in record[i][:stop[i]])
        if stop[i] is not None and mass>2*tau:bad+=p[i]
        bit=[sum(p[j] for j in I if X[j][t]) for t in range(n)]
        maxmiss=max(maxmiss,max(min(q,mass-q) for q in bit))
        errors.append({t for t,_ in record[i][stop[i]:] if (bit[t]>mass/2)!=X[i][t]}
                      if stop[i] is not None else set())
    assert bad<=2*diff+1e-10
    freq=[0]*len(X)
    for sample in combinations(range(n),2):
        charge(len(X))
        obs=keys(J|set(sample))
        mass=Counter()
        for key,v in zip(obs,p):mass[key]+=v
        for i,e in enumerate(errors):
            if e.intersection(sample):
                freq[i]+=1
                assert mass[obs[i]]<=maxmiss+1e-10
    for i,e in enumerate(errors):
        assert freq[i]==comb(n,2)-comb(n-len(e),2)
        assert freq[i]/comb(n,2)+1e-10>=1-exp(-2*len(e)/n)
    return bad,diff
for a in (0,2,6):
    pairs=[trial(a) for _ in range(20)]
    print("prior",a,"bad",sum(x for x,y in pairs),"diff",sum(y for x,y in pairs),charged)

