"""Exact expected check counts in units of 1/64, over all simple six-node graphs."""
from policies import *
from functools import cache
def order(edges,leaf):
    degree=Counter(itertools.chain(*edges))
    bonus=Counter()
    if leaf:
        for e in edges:
            if len(e)==2:
                u,v=e
                bonus[u]+=degree[v]==1
                bonus[v]+=degree[u]==1
    return min(degree,key=lambda v:(-degree[v],-bonus[v],v))
@cache
def costs(edges):
    if not edges:return (0,0,0)
    optimal=999
    regular=order(edges,False)
    leaf=order(edges,True)
    for vertex in set(itertools.chain(*edges)):
        success=costs(tuple(e for e in edges if vertex not in e))
        fail=costs(tuple(sorted(tuple(v for v in e if v!=vertex)for e in edges if e!=(vertex,))))
        def cost(i):
            assert (success[i]+fail[i])%2==0
            return 64+(success[i]+fail[i])//2
        optimal=min(optimal,cost(0))
        if vertex==regular:degree_value=cost(1)
        if vertex==leaf:leaf_value=cost(2)
    assert optimal<=min(degree_value,leaf_value)
    return optimal,degree_value,leaf_value
def evaluate(n):
    pairs=list(itertools.combinations(range(n),2))
    result=Counter()
    total=Counter()
    largest=0
    example=None
    for mask in range(1<<len(pairs)):
        edges=tuple(e for i,e in enumerate(pairs)if mask>>i&1)
        opt,basic,leaf=costs(edges)
        result['better'if leaf<basic else 'worse'if leaf>basic else 'equal']+=1
        result['degree_suboptimal']+=basic>opt
        result['leaf_suboptimal']+=leaf>opt
        total['degree']+=basic-opt
        total['leaf']+=leaf-opt
        if leaf-basic>largest:
            largest=leaf-basic
            example=list(map(list,edges))
    return dict(result=dict(result),regret={k:str(F(v,64))for k,v in total.items()},largest=str(F(largest,64)),example=example)
def real():
    out={}
    for c in modules:
        m=load(base/(c+'.json'))
        rows=load(base/(c+'.probes.json'))
        edges=[r['vs']for r in m['pairs']if r['status']=='hit']
        trace=[]
        while True:
            graph=[[v for v in e if v not in trace]for e in edges]
            graph=list(filter(bool,graph))
            if not graph:break
            probe=order(graph,True)
            trace.append(probe)
            if rows['probes'][probe]['status']=='hit':
                edges=[e for e in edges if probe not in e]
        assert edges==rows['results']['degree']['unresolved']
        out[c]=len(trace)
    return out
def check():
    small=evaluate(5)
    from stress import score
    assert small['regret']['degree']==score(True)['sumgap'] and small['result']['degree_suboptimal']==80
    return dict(five=small,six=evaluate(6),real=real())
if __name__=='__main__':
    res=check();print(res);write(base/'local.json',res)
