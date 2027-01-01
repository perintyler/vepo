from math import comb, prod, log, sqrt, ceil
from fractions import Fraction as Q
from itertools import product, combinations_with_replacement

charged = 6000
def cost(k=1):
    global charged
    charged += k
    assert charged <= 185000

def compositions(n,d):
    out = {}
    for z in combinations_with_replacement(range(n+1), d):
        cost()
        out[z] = tuple(b-a for a,b in zip((0,)+z,z+(n,)))
    return out

def weights(n,odds):
    f = [1]
    for a in odds:
        cost(len(f))
        f = [u+a*v for u,v in zip(f+[0],[0]+f)]
    assert len(f)==n+1
    return f

def dist(x,y):
    return max(abs(a-b) for a,b in zip(x,y))

def shell(n,d,s):
    X = compositions(n,d)
    modes, laws = [], []
    for k in range(s):
        f = [weights(n,[1+(j+3*i)%3 if i!=k else 101+j%4 for j in range(n)]) for i in range(d+1)]
        cost(len(X))
        law = {z:prod(w[a] for w,a in zip(f,x)) for z,x in X.items()}
        modes.append(max(law,key=law.get))
        laws.append(law)
    best = -1
    for z,x in X.items():
        cost(s)
        pairs = []
        for mode in modes:
            diff = [a-b for a,b in zip(x,X[mode])]
            pairs.append((min(max(diff),-min(diff)),diff.index(max(diff)),diff.index(min(diff))))
        gap = min(a for a,i,j in pairs)
        radius = min(gap//4,min(x)//2)
        if radius>best:
            best,target,transfers = radius,z,pairs
    assert best>0
    normalizers = [sum(w.values()) for w in laws]
    cost(len(X)*s)
    mix = {z:sum(Q(w[z],a*s) for w,a in zip(laws,normalizers)) for z in X}
    buckets = {}
    for point,p in mix.items():
        cost()
        # First equality along a target comb ordered by decreasing distance.
        h = dist(point,target)
        i = next(i for i,u in enumerate(point) if abs(u-target[i])==h)
        key = (-h,i,point[i])
        buckets[key] = buckets.get(key,0)+p
    tail,mean,inner = 1,0.,0.
    for (neg,i,v),a in sorted(buckets.items()):
        cost()
        t = float(a/tail)
        mean += t
        if 1<=-neg<=best:
            inner += t
        tail -= a
    assert tail==0
    for w,(gap,i,j) in zip(laws,transfers):
        for point,x in X.items():
            cost()
            if dist(point,target)<best:
                y = list(x)
                y[i] -= 1
                y[j] += 1
                dest = tuple(sum(y[:k]) for k in range(1,d+1))
                assert dist(dest,target)<=dist(point,target)+1
                assert w[dest]*n >= w[point]*(n+best)
    assert inner+1e-12 >= best*best/(n+best)
    print("shell",n,d,s,target,best,len(buckets),round(mean,5),round(inner,5))

def grid(n,d,g):
    X = compositions(n,d)
    curves = []
    for t in product(range(1,g+1),repeat=d+1):
        cost()
        if max(t)!=g:
            continue
        A = sum(i*i for i in t)
        block = [[comb(n,j)*(i*i)**j*(A-i*i)**(n-j) for j in range(n+1)] for i in t]
        cost(len(X)+(d+1)*(n+1))
        w = [prod(c[a] for c,a in zip(block,x)) for x in X.values()]
        tot = sum(w)
        curves.append([v/tot for v in w])
    cost(len(X)*(len(curves)+1))
    masses = [sum(row)/len(row) for row in zip(*curves)]
    worst = 0
    for x in X.values():
        M = max(x)
        t = [max(1,ceil(g*sqrt(a/M))) for a in x]
        assert max(t)==g
        A = sum(i*i for i in t)
        chi = sum((a/n-i*i/A)**2/((i*i/A)*(1-i*i/A)) for a,i in zip(x,t))
        worst = max(chi,worst)
    assert abs(sum(masses)-1)<1e-10
    assert -log(min(masses)) <= log(len(curves))+(d+1)*log(n+1)+n*worst+1e-9
    print("net",n,d,g,len(curves),round(-log(min(masses)),5),round(worst*g*g,5))

for n,d in [(24,2),(60,2),(16,3)]:
    for s in [1,2]:
        shell(n,d,s)
for n,d in [(20,2),(8,3)]:
    for g in [1,2,3,4]:
        grid(n,d,g)
print("charged",charged)
