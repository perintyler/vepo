"""Minimal non-equivalences in bundled addition families."""
from itertools import combinations
from historyfrontier_minimal_control import minimal
from historyfrontier_verify_control import answer,subsets


def run(where,build=False):
    ids=[3,0,2,1]
    edges=list(combinations(ids,2))
    graphs=list(subsets(edges))
    # Full exposure, so edge equality is full substitutability.
    words=[[x,y] for x,y in edges]+[[3,0,0,1]]
    count=0
    hits=0
    for g in graphs:
        for bundle in [False,True]:
            bad={i for i,h in enumerate(graphs) if set(g)<set(h)
                 and (not bundle or len(h)>=len(g)+2)}
            border=minimal(bad,lambda i,j:set(graphs[i])<=set(graphs[j]))
            assert all(len(graphs[i])==len(g)+1+int(bundle) for i in border)
            mask={i:sum(1<<j for j,w in enumerate(words)
                     if answer(graphs[i],w)!=answer(g,w)) for i in bad}
            for s in range(1<<len(words)):
                ok=all(mask[i]&s for i in border)
                assert ok==all(mask[i]&s for i in bad)
                count+=1
                hits+=ok
    assert 0<hits<count
    print(count,"menus and families,",hits,"complete")
