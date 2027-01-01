"""Compare against all DAG completions through one optimistic distance matrix."""
from collections import Counter
from math import inf
from ancestor_color import Kind, World, score
from ancestor_basis import observe


def matrix(graph, inputs):
    data=World(graph,dict.fromkeys(graph,0))
    return dict(zip(sorted(graph),zip(*(data.distances(x) for x in inputs))))


def optimistic(graph,pending,inputs):
    assert all(not graph[p] for p in pending)
    original=matrix(graph,inputs)
    # Propagate which pending sinks each candidate can already reach.
    from graphlib import TopologicalSorter
    reach={}
    for v in TopologicalSorter(graph).static_order():
        reach[v]={v} if v in pending else set().union(*(reach[p] for p in graph[v]))
    fresh=min(graph)-1
    result={}
    for v in [fresh,*graph]:
        allowed=pending-reach.get(v,set())
        if not allowed:
            continue
        old=original.get(v,(inf,)*len(inputs))
        new=tuple(min(d,1+min(original[p][j] for p in allowed)) for j,d in enumerate(old))
        if new!=old:
            result[v]=new
    return original,result


def dominated(v,col,old):
    # An attack must use a changed coordinate. For each such coordinate
    # does one baseline competitor exclude it on the full finite support?
    support=[i for i,n in enumerate(col) if n!=inf]
    covered=set()
    required={i for i in support if v not in old or col[i]<old[v][i]}
    for u,row in old.items():
        if all(row[i]<=col[i] for i in support):
            if u<=v:
                return True
            covered.update(i for i in required if row[i]<col[i])
            if covered==required:
                return True
    return False


def refute(oracle,old,v,col):
    ids=sorted(old)
    rows={Kind(i):([cost]+[old[u][i] for u in ids],[0]*(1+len(old)))
          for i,cost in enumerate(col)}
    rules=[(0,j,u<=v) for j,u in enumerate(ids,1)]
    model=oracle.cone(rows,[0],rules)
    if model:
        x=[0]*len(col)
        for kind,count,_ in model:
            x[kind.i]=count
        assert observe(old,x) is None or observe({v:col},x)<observe(old,x)
        return tuple(x)


def invariant(oracle,graph,pending,inputs,stats):
    old,new=optimistic(graph,pending,inputs)
    unknown=[]
    for v,col in new.items():
        if not dominated(v,col,old):
            unknown.append(v)
    stats['checks']+=1
    stats['unknown']+=bool(unknown)
    stats['columns']+=len(new)
    stats['dismissed']+=len(new)-len(unknown)
    for v in unknown:
        witness=refute(oracle,old,v,new[v])
        if witness:
            stats['refuted']+=1
            return v,witness
    stats['LP_only']+=bool(unknown)
    return None
