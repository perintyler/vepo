from isolate339 import *
def regions(V,C,w):
    active,_=peel(V,C,w)
    if not active:return []
    assert len(active)>1
    rows=[r for c in C if len(r:={abs(x)for x in c}&active)>=2]
    # Refine by each deletion using component signatures.
    parts=[active]
    for j in range(len(rows)):
        w.charge('arcs',sum(map(len,rows)))
        parent={i:i for i in active}
        def root(x):
            while x!=parent[x]:
                parent[x]=parent[parent[x]]
                x=parent[x]
            return x
        for k,row in enumerate(rows):
            if k==j:continue
            a=root(next(iter(row)))
            for v in row:parent[root(v)]=a
        groups=defaultdict(set)
        for i in active:groups[root(i)].add(i)
        if len(groups)>1:
            parts=[p&g for p in parts for g in groups.values()if p&g]
    if len(parts)==1:return parts
    return [s for t in parts if len(t)>1 for s in regions(t,C,w)]
if __name__=='__main__':
    _,_,_,V,C,L=data()
    w=Work();regions0=regions(V,C,w)
    print('summary',len(regions0),sum(map(len,regions0)),w)
    for U in sorted(regions0,key=len,reverse=True)[:10]:
        rows=[r for c in C if len(r:={abs(x)for x in c}&U)>=2]
        print(len(U),files(U,L),len(rows),Counter(map(len,rows)))

