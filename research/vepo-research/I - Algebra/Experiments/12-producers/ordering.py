from itertools import permutations,combinations,product
from producers import Problem,Refused
from line_order import File,Hunk

def intermezzo(n,pairs,triples):
    anchors=[(0,i) for i in range(2*(n+len(triples)))]
    gap=lambda k:tuple(anchors[2*k:2*k+2])
    tasks={j:[Hunk(gap(j-1),1,1,(b'x',))] for j in range(1,n+1)}
    for a,b in pairs:
        tasks[b].append(Hunk((gap(a-1)[0],(a,0)),1,1))
    for i,(a,b,c) in enumerate(triples):
        x,y=gap(n+i)
        tasks[a].append(Hunk((x,y),1,1))
        tasks[b].append(Hunk((x,y),1,1,(b'x',)))
        tasks[c].append(Hunk((x,(b,1),y),1,2))
    return len(anchors),tasks

def check(n,pairs,triples):
    size,ops=intermezzo(n,pairs,triples)
    p=Problem()
    p.add(0,0,size,ops,token_rules=False)
    actual=set()
    for perm in permutations(ops):
        before=lambda a,b:perm.index(a)<perm.index(b)
        ok=(all(before(a,b) for a,b in pairs) and
            all(before(b,c) and (before(a,b) or before(c,a)) for a,b,c in triples))
        state=File(0,[b'x']*size)
        try:
            for j in perm:
                state.apply(j,ops[j])
        except ValueError:
            assert not ok
            continue
        assert ok
        actual.add(perm)
    domains={(s,j):sorted(ws) for s,(ws,rs,ks) in p.sites.items() for j in rs}
    accepted=set()
    for choices in product(*domains.values()):
        try:
            graph=p.certificate(dict(zip(domains,choices)))
        except Refused:
            continue
        for order in permutations(ops):
            seq=(0,)+order
            if all(seq.index(a)<seq.index(b) for a,b in graph):
                assert order not in accepted
                accepted.add(order)
    assert actual==accepted
    return len(actual)

vertices=range(1,5)
catalog=list(permutations(vertices,2))
runs=[check(4,pairs,[(1,2,3)]) for k in range(4) for pairs in combinations(catalog,k)]
print(len(runs),'instances',len(runs)*24,'permutations',sum(runs),'valid',runs.count(0),'unsatisfiable')
print('two triples',check(6,[(2,5),(4,1)],[(1,2,3),(4,5,6)]))
