"""Compute endpoint-link closure on every nonempty exposure of each four-site DAG."""
from historyreachfree_search_control import graphs,answer,distances,permutations,combinations


def survey(g,n):
    total=missing=closed=0
    ds=[distances(g,x) for x in range(n)]
    ans={(x,y):answer(g,[x,y]) for x,y in permutations(range(n),2)}
    for size in range(1,n+1):
        for ids in combinations(range(n),size):
            total+=1
            links=[(x,y) for x,y in permutations(ids,2) if ans[x,y] and ans[x,y][1]==y]
            inferred={x:set(distances(links,x)) for x in ids}
            real={x:set(ds[x]).intersection(ids) for x in ids}
            assert all(inferred[x]<=real[x] for x in ids)
            missing+=int(inferred!=real)
            if all(x not in ids or y in ids for x,y in g):
                closed+=1
                assert inferred==real
    return total,missing,closed


def run(where,build=False):
    a,b,c=map(sum,zip(*(survey(g,4) for g in graphs(4))))
    assert a==543*15 and 0<b<a-c
    print(a,"exposures,",b,"with missing reach,",c,"closed")
