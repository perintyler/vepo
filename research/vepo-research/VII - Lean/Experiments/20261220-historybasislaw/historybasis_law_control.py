"""Explore every one-step deletion from every target, including equivalent profiles."""
from historybasis_list_control import items,indices,edges,minimal,N


def run(where,build=False):
    # Record reachable terminal lengths under arbitrary redundant deletions.
    sizes=[]
    for q in range(1<<N):
        ids=indices(q)
        moves=[q^(1<<i) for i in ids if len(set(items[i]))<2 or any(
               i!=j and edges[j][i] for j in ids)]
        possible=set().union(*(sizes[r] for r in moves)) if moves else {len(ids)}
        assert len(possible)==1
        assert bool(moves)!=minimal(q,q)
        sizes.append(possible)
    assert sizes[-1]=={2}
    print(len(sizes),"target families with no order dependence, maximum",max(map(max,sizes)))
