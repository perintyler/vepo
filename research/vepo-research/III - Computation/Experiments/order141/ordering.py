from collections import Counter,defaultdict
from graphlib import TopologicalSorter,CycleError
from plan import best
def compile_order(p,K,stats):
    deps=defaultdict(set)
    seen=set()
    def nextstate(fresh,known,k,prev):
        if not fresh and not known:return
        assert stats['decisions']<2999990
        stats['decisions']+=1
        u,h=len(fresh),len(known)
        q,t=best(u,h,k)[1] if u else (0,h)
        node=fresh[:q]+known[:t]
        if prev is not None:deps[node].add(prev)
        else:deps[node]
        state=(fresh,known,k)
        if state in seen:return
        assert stats['states']<349990
        stats['states']+=1
        seen.add(state)
        nextstate(fresh[q:],known[t:],k-1,node)
        for j in range(q):
            nextstate(fresh[j+1:],known+fresh[:j],k,node)
    nextstate(tuple(range(p)),(),K,None)
    stats['edges']+=sum(map(len,deps.values()))
    stats['nodes']+=len(deps)
    return {node:i for i,node in enumerate(TopologicalSorter(deps).static_order())}

