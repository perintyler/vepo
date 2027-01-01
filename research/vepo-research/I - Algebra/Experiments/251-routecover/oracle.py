from routecover import covers, minimum
from itertools import product,combinations,combinations_with_replacement
from random import Random
cases=visits=trials=0
def visit(ps,m,k):
    global cases,visits,trials
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+((i,j),) for i in row for p in paths[i]]
    routes=paths[len(ps)-1]
    def order(p,mask):
        edges={(a,b) for a,b in combinations(p,2) if m[a]&m[b]&mask}
        for x in p:
            edges|={(a,b) for a in p for b in p if (a,x) in edges and (x,b) in edges}
        return edges
    rel=[order(p,-1) for p in routes]
    expected={(a,b) for p,r in zip(routes,rel) for a,b in r if not any((a,x) in r and (x,b) in r for x in p)}
    result=covers(ps,m)[0]
    assert result=={(a,b):m[a]&m[b] for a,b in expected}
    good=[]
    for mask in range(1<<k):
        same=all(order(p,mask)==r for p,r in zip(routes,rel))
        assert same==all(x&mask for x in result.values())
        if same:good.append(mask)
    assert minimum(result.values())[0]==min(good,key=lambda x:(x.bit_count(),x))
    cases+=1
    visits+=len(routes)
    trials+=1<<k
    assert visits<=1000000 and trials<=2000000
for n in range(1,4):
    ps=[tuple(range(-1,j)) for j in range(n)]
    edges=[(i,j) for j,row in enumerate(ps) for i in row]
    for weights in product(range(4),repeat=len(edges)):
        visit(ps,dict(zip(edges,weights)),2)
rng=Random(251)
for n in (5,8,11):
    for _ in range(100):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.25] for j in range(n)]
        visit(ps,{(i,j):rng.randrange(16) for j,row in enumerate(ps) for i in row},4)
print(cases,visits,trials,flush=True)

def price(formula,positive):
    # All edges are bit toggles at previously known snapshots.
    ps=[]
    m={}
    bits={-1:0}
    def step(pairs):
        j=len(ps)
        ps.append([])
        for i,x in pairs:
            assert 1<=x.bit_count()<=2
            ps[j].append(i)
            assert bits.setdefault(j,bits[i]^x)==bits[i]^x
            m[i,j]=x
        return j
    def choose(i,branches):
        pending=[]
        for row in branches:
            v=i
            for x in row[:-1]:v=step([(v,x)])
            pending.append((v,row[-1]))
        return step(pending)
    occ=[(c,x) for c,row in enumerate(formula) for x in row]
    if positive:
        left,right,z=1,2,4
        mid=step([(-1,left|z)])
        for v in (1,2):
            mid=choose(mid,[[left|(8<<i) for i,(c,x) in enumerate(occ) if x==v*sign for _ in range(2)] or [left,left] for sign in (-1,1)])
        for c in range(len(formula)):
            mid=choose(mid,[[right|(8<<i)]*2 for i,(j,x) in enumerate(occ) if j==c])
        mid=step([(mid,right|z)])
        mid=step([(mid,left)])
        sink=step([(mid,right)]+[(step([( -1,x)]),x) for x in [left,right]+[8<<i for i in range(len(occ))]])
        base=len(occ)+2
    else:
        base=len(occ)
        rows=[]
        for i,(a,x) in enumerate(occ):
            for j,(b,y) in enumerate(occ[:i]):
                if a==b or x==-y:rows.append([(1<<i)|(1<<j)]*2)
            for j in range(len(formula)-1):rows.append([(1<<i)|(1<<(len(occ)+j))]*2)
        sink=choose(-1,rows)
    assert bits[sink]==0
    return minimum(covers(ps,m)[0].values())[0].bit_count()-base
clauses=list(combinations_with_replacement([-2,-1,1,2],2))
total=sat=0
for length in (1,2,3):
    for f in combinations_with_replacement(clauses,length):
        yes=any(all(any(v[abs(x)-1]==(x>0) for x in row) for row in f) for v in product((False,True),repeat=2))
        assert price(f,True)==yes and price(f,False)==-yes
        total+=1
        sat+=yes
print("prices",total,sat)
