"""Test each reference plan against every comparison graph."""
from historyreference_choice_control import certs,family
from historyunknown_raw_control import emit
from range_order_control import answer


def check(where,ids,graphs):
    plans=certs(where,ids,graphs)
    keys=sorted({(x,y,k) for p in plans for (x,y),k in p})
    chains=dict(zip(keys,emit(where,keys),strict=True))
    tables=[{((x,y),k):answer(g+chain,[x,100])[1]==y
             for (x,y,k),chain in chains.items()} for g in graphs]
    count=0
    for a,p,fa in zip(graphs,plans,tables,strict=True):
        for d,fd in zip(graphs,tables,strict=True):
            assert all(fa[q]==fd[q] for q in p)==(set(a)==set(d))
            count+=1
    return count


def run(where,build=False):
    total=sum(check(where,ids,list(family(ids))) for ids in
              [[0,1,2,3,4,5],[5,3,9,2,11,7]])
    assert total==28800
    print(total,"ordered comparisons")
