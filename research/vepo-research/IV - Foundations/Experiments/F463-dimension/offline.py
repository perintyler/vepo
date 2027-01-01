from itertools import product
from functools import cache
units=0
def charge():
    global units
    assert units+1<=750000
    units+=1
@cache
def shapes(n):
    if n==1:return [()]
    out=[]
    for i in range(0,(n-1)//2+1):
        j=n-1-i
        for a in shapes(i) if i else [None]:
            for b in shapes(j):
                if i==j and a>b:continue
                charge()
                out.append((a,b) if a is not None else (b,))
    return out

@cache
def zero(t):
    charge()
    (a,b),(c,d)=[zero(u) for u in t]+[(1,1)]*(2-len(t))
    return b*d,a*d+b*c
from itertools import combinations
from collections import Counter

def build(t):
    graph=[[]]
    def add(i,t):
        j=len(graph)
        graph.append([i])
        graph[i].append(j)
        for child in t:add(j,child)
    add(0,t)
    return graph

def inspect(g):
    @cache
    def msg(i,j):
        charge()
        v=[msg(k,i) for k in g[i] if k!=j]
        (a,b,_),(c,d,_)=(v+[(1,1,0)]*2)[:2]
        return b*d,a*d+b*c,1+sum(s for _,_,s in v)
    def sites(i):
        return [msg(j,i) for j in g[i]]+[(1,1,0)]*(3-len(g[i]))
    def weights(i):
        v=sites(i)
        return [a*v[j-2][1]*v[j-1][1] for j,(a,b,s) in enumerate(v)]
    n=len(g)
    z=sum(weights(0))
    if z**3>=2**(2*n+3):return None
    assert n%3
    centers=set()
    for i in range(n):
        w=weights(i)
        assert sum(w)==z and max(w)*5<=2*z
        pattern=tuple(sorted(s%3 for _,_,s in sites(i)))
        if pattern==((1,1,1) if n%3==1 else (1,1,2)):centers.add(i)
        else:assert pattern==((0,0,0) if n%3==1 else (0,0,1))
    assert len(centers)==n//3 and all(not centers.intersection(g[i]) for i in centers)
    return centers

def test(g):
    n=len(g)
    centers=inspect(g)
    if centers is None:return
    stats[n]+=1
    edges=[(i,j) for i in range(n) for j in g[i] if i<j]
    for u,v in combinations([i for i in range(n) if len(g[i])<3],2):
        def path(i,prev):
            if i==v:return []
            for j in g[i]:
                if j!=prev and (rest:=path(j,i)) is not None:
                    return [(i,j)]+rest
        for a,b in path(u,-1):
            charge()
            h=[z[:] for z in g]
            h[a].remove(b)
            h[b].remove(a)
            h[u].append(v)
            h[v].append(u)
            if inspect(h) is None:break
        else:
            assert n%3==2 and (u,v) in edges and not {u,v}&centers
    # Find a matching covering all saturated vertices, avoiding ordinary to ordinary.
    allowed=[(i,j) for i,j in edges if {i,j}&centers]
    for subset in combinations(allowed,len(centers)):
        charge()
        used=set(sum(subset,()))
        if len(used)==2*len(subset) and all(i in used or len(g[i])<3 for i in range(n)):break
    else:raise AssertionError()
    if n>8:return
    def bit(i,j):return 1<<(3*i+g[i].index(j))
    private=[(i,j) for i in range(n) for j in range(len(g[i]),3)]
    states=[]
    subspace=[]
    for y in range(1<<(len(private)-1)):
        charge()
        y=2*y+y.bit_count()%2
        x=sum(((y>>k)&1)<<(3*i+j) for k,(i,j) in enumerate(private))
        for i in reversed(range(1,n)):
            j=g[i][0]
            if (x>>(3*i)&7).bit_count()%2:
                x|=bit(i,j)|bit(j,i)
        alt=x
        for i in range(n):
            # To obtain odd parity at every vertex, add a fixed valid solution later.
            assert (x>>(3*i)&7).bit_count()%2==0
        if all(((x>>(3*i+(g[i].index(j)+1)%3))^(x>>(3*j+(g[j].index(i)+1)%3)))&1==0
               for i,j in subset):
            subspace.append(alt)
        seed=sum(bit(i,j)|bit(j,i) for i,j in subset)+sum(
            1<<(3*i+len(g[i])) for i in range(n) if i not in used)
        x^=seed
        if all((x>>(3*i)&7).bit_count()==1 for i in range(n)):states.append(x)
    diff=set()
    for x,y in product(states,repeat=2):
        charge()
        diff.add(x^y)
    assert len(subspace)>=1<<(n+1-len(subset)) and set(subspace)<=diff
    print('witness',n,len(states),len(subspace),len(diff))

stats=Counter()
test([[]])
for n in range(2,14):
    for t in shapes(n-1):test(build(t))
print('near trees',sorted(stats.items()))
print('units including replay',2*units)
