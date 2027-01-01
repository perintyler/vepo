"""Run the cutoff bit on every sink test in four-site forward graphs."""
from itertools import combinations,product
from historyunknown_raw_control import emit,distances,answer


def subsets(edges):
    for bits in product([0,1],repeat=len(edges)):
        yield [e for e,t in zip(edges,bits) if t]


def probes(where,queries):
    qs=sorted(set(queries))
    keys=[(x,y,k+1+int(x<y)) for x,y,k in qs]
    return dict(zip(qs,emit(where,keys),strict=True))


def read(g,q,chains):
    x,y,k=q
    return answer(g+chains[q],[x,100])[1]==y


def run(where,build=False):
    ids=[2,0,3,1]
    qs=[(x,y,k) for x,y,k in product(ids,ids,range(4)) if x!=y]
    chains=probes(where,qs)
    total=0
    for g in subsets(list(combinations(ids,2))):
        for q in qs:
            x,y,k=q
            if all(i!=y for i,j in g):
                assert read(g,q,chains)==(distances(g,x).get(y,99)<=k)
                total+=1
    print(total,"sink tests")
