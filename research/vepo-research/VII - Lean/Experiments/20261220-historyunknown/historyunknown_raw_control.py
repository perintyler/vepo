"""Apply real chain edges, tabulate only raw IDs, and compare to direct evaluation."""
from itertools import permutations,product
from historypairexact_chain_control import emit
from range_order_control import answer
from walk_local_control import distances


def small():
    arcs=list(permutations(range(3),2))
    return [([e for e,b in zip(arcs,bits) if b],range(3)) for bits in product([0,1],repeat=6)]


def tables(where,graphs,ceiling=None):
    caps=[max(d for i in ids for d in distances(g,i).values()) for g,ids in graphs]
    if ceiling is not None:
        assert max(caps)<=ceiling
        caps=[ceiling]*len(graphs)
    keys=sorted({(x,y,l) for (_,ids),c in zip(graphs,caps)
                 for x,y in permutations(ids,2) for l in range(1,2*c+3)})
    chains=dict(zip(keys,emit(where,keys),strict=True))
    for (g,ids),c in zip(graphs,caps):
        output={}
        for x,y in permutations(ids,2):
            row=[0]
            for l in range(1,2*c+3):
                row.append(answer(g+chains[x,y,l],[x,100])[1])
            output[x,y]=row
        yield g,c,output


def run(where,build=False):
    changed=trials=0
    for g,c,output in tables(where,small()):
        for (x,y),row in output.items():
            old=answer(g,[x,y])
            for l,z in enumerate(row[1:],1):
                trials+=1
                expected=x if old is None else min((l,x),(old[0]+1,old[1]))[1]
                assert z==expected
                changed+=int(z!=x)
    assert changed and changed<trials
    print(trials,"raw IDs,",changed,"different from the anchor")
