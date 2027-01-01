from itertools import combinations,product,permutations
from collections import Counter
units=0
def charge():
    global units
    assert units+18564<=750000
    units+=1
groups=list(combinations(range(5),3))
edges=list(combinations(range(5),2))
graphs={}
for mask in range(1<<10):
    charge()
    es=[e for j,e in enumerate(edges) if mask>>j&1]
    if max(Counter(sum(es,())).values(),default=0)>3:continue
    tris=tuple(t for t in groups if all(e in es for e in combinations(t,2)))
    required=sorted({e for t in tris for e in combinations(t,2)})
    graphs[tris]=required
def walk(ts,rem):
    charge()
    if not any(rem):
        yield ts
        return
    for t in groups:
        if ts and t<ts[-1] or any(not rem[i] for i in t):continue
        yield from walk(ts+[t],[r-(i in t) for i,r in enumerate(rem)])
def assignment(ts,es):
    nbs=[sorted(j for j in range(5) if tuple(sorted((i,j))) in es) for i in range(5)]
    def go(rows):
        i=len(rows)
        if i==5:return rows
        for p in permutations(ts[i]):
            charge()
            if all(j>=i or p[k]!=rows[j][nbs[j].index(i)] for k,j in enumerate(nbs[i])):
                r=go(rows+[p])
                if r:return r
    return go([])

bounds=Counter()
best=(1000,)
for ts in walk([],[3]*5):
    ms=Counter()
    for a in range(5):
        for b in [*range(a+1,6),5]:
            charge()
            ms[tuple(i for i,t in enumerate(ts) if 0<sum(a<=x<b for x in t)<3)]+=1
    base=sum(w*((5*len(m)+2)//3) for m,w in ms.items())
    for tris,es in graphs.items():
        charge()
        lower=base+sum(w for m,w in ms.items() if len(m)==3 and m not in tris)
        bounds[lower]+=1
        upper=sum(w*(2*len(m)-int(any(set(t)<=set(m) for t in tris))) for m,w in ms.items())
        if upper<best[0]:
            layout=assignment(ts,es)
            if layout:
                best=(upper,ts,tris,es,layout,ms)
print('types',len(graphs),'bound',min(bounds),'best',best)
print('charged incl replay',2*units)
