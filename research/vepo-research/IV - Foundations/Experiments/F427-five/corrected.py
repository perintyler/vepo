from itertools import combinations, product
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
def audit(d):
    rows=[['000','001','010','011','1'],['000','001','01','10','11'],['00','010','011','10','11']]
    for k in range(d-5):
        rows=[['0'+p for p in row]+['1'] for row in rows]
    base=[list(range(i*d,(i+1)*d)) for i in range(3)]
    paths=sum(rows,[])
    codes=[p.ljust(d,'0')+format(i,'08b') for i,p in enumerate(paths)]
    reps=[0,1,2,3,d+3,d+4]+list(range(5,d))
    def answers(groups):
        charge(3*d*d)
        return {x:tuple(sorted({next(i for i,(a,b) in enumerate(zip(codes[x],codes[y])) if a!=b)
                        for y in g if x!=y})) for g in groups for x in g}
    obs=answers(base)
    assert all(obs[x]==tuple(range(len(paths[x]))) for x in obs)
    edges=set()
    pairviews=set()
    cases=0
    for x,y in combinations(reps,2):
        charge(3*d*d)
        t=next(i for i,row in enumerate(rows) if {paths[x],paths[y]}<=set(row))
        g=[row.copy() for row in base]
        for a in (x,y):
            u,v=divmod(a,d)
            j=rows[t].index(paths[a])
            g[t][j],g[u][v]=g[u][v],g[t][j]
        assert answers(g)==obs
        assert sorted(sum(g,[]))==list(range(3*d))
        view=frozenset(tuple(sorted(e)) for row in g for e in combinations(row,2))
        pairviews.add(view)
        edges.update(view)
        cases+=1
    assert len(reps)==d+1 and set(combinations(sorted(reps),2))<=edges and len(pairviews)>1
    print('size',d,'sites',3*d,'clique',len(reps),'witnesses',cases,'pair views',len(pairviews))
for d in range(5,13): audit(d)
charge(4**4)
assert any(len(set(p))==4 for p in product(range(4),repeat=4))
print('charged incl replay',units*2)
