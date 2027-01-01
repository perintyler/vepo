"""Distribution-free enumeration of all labelled graphs on five vertices."""
from policies import *
from functools import cache
from held.held import exhaustive
def score(duplicates=False):
    names='abcde'
    pairs=list(itertools.combinations(names,2))
    costs=dict.fromkeys(names,1)
    probs=dict.fromkeys(names,F(1,2))
    @cache
    def greedy(edges):
        if not edges:return F(0)
        degree=Counter(itertools.chain(*edges))
        v=min(degree,key=lambda v:(-degree[v],v))
        hit=tuple(e for e in edges if v not in e)
        miss=[tuple(x for x in e if x!=v)for e in edges if e!=(v,)]
        if not duplicates:miss=set(miss)
        return 1+(greedy(hit)+greedy(tuple(sorted(miss))))/2
    total=0
    n=0
    witness=None
    worst=F(0)
    for mask in range(1<<len(pairs)):
        edges=tuple(pair for i,pair in enumerate(pairs)if mask>>i&1)
        a,value=choose(edges,costs,probs,{})
        assert (a,value)==exhaustive(edges,costs,probs,{})
        g=greedy(edges)
        assert g>=value
        if g>value:
            n+=1
            if g-value>worst:
                witness=dict(edges=list(map(list,edges)),next=a,expected=str(value),greedy=str(g))
                worst=g-value
        total+=g-value
    return dict(graphs=1<<len(pairs),strict=n,maxgap=str(worst),sumgap=str(total),witness=witness)
if __name__=='__main__':
    res=score();print(res);write(base/'stress.json',res)
