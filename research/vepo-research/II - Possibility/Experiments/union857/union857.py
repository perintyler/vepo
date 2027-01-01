from closure855 import lifetime,verify,Budget,json,Path,defaultdict
from ideals856 import inputs
from nearest_reduce import representatives
from graphlib import TopologicalSorter
E=Path(__file__).parent

def components(groups,rules,w):
    arcs=set()
    for N,P in rules:
        w.charge('arcs',len(N)*len(P),2000000)
        arcs.update((p,n) for p in P for n in N)
    rep=representatives(set(groups),[(-p,n) for p,n in arcs],w)
    blocks=defaultdict(set)
    graph=TopologicalSorter()
    for i in sorted(groups):
        k=abs(rep[i])
        blocks[k].add(i)
        graph.add(k)
    for p,n in sorted(arcs):
        a,b=abs(rep[p]),abs(rep[n])
        if a!=b:graph.add(b,a)
    return [frozenset(blocks[k]) for k in graph.static_order()],len(arcs)

def context(C,rules,w):
    left=[];right=[]
    for N,P in rules:
        w.charge('incidence',len(N)+len(P))
        if N&C and P&C:
            if N<=C:left.append((N,P&C,P-C))
            if P<=C:right.append((P,N&C,N-C))
    return left,right

def relevant(C,local,static):
    return [(n,p) for n,p,t in local if not t&static]

def path(C,weights,rules,b,T,w):
    # Find a path from empty to T. Use complemented reversed coordinates on second leg.
    v=sorted(T&C)
    if len(v)>12:raise OverflowError('subset width')
    w.charge('subsets',1<<len(v),2000000)
    paths={0:[]}
    for m in range(1,1<<len(v)):
        selected={i for j,i in enumerate(v) if m>>j&1}
        w.charge('tested',len(rules))
        if any(a<=selected and not p&selected for a,p in rules):continue
        sub=m
        while sub:
            w.charge('moves',len(v))
            if m^sub in paths:
                block={i for j,i in enumerate(v) if sub>>j&1}
                if sum(weights[i] for i in block)<=b:
                    paths[m]=paths[m^sub]+[block]
                    break
            sub=(sub-1)&m
    return paths.get((1<<len(v))-1)

def ordered(weights,rules,b,T,w):
    V=set(weights)
    if any(n<=T and not p&T for n,p in rules):return
    blocks,_=components(weights,rules,w)
    left=[];right=[]
    for C in blocks:
        l,r=context(C,rules,w)
        a=path(C,weights,relevant(C,l,T),b,T,w)
        c=path(C,weights,relevant(C,r,V-T),b,V-T,w)
        if a is None or c is None:return
        left.extend(a);right.extend(c[::-1])
    return left,right

if __name__=='__main__':
    for k,tag,A,C,H,steps in inputs():
        w=Budget()
        bound=max(map(len,steps))
        groups,rules=lifetime(A,C,H,w)
        blocks,edges=components(groups,rules,w)
        hard=[]
        for g in blocks:
            size=sum(len(groups[i]) for i in g)
            if size<=bound:continue
            l,r=context(g,rules,w)
            hard.append((len(g),size,len(set().union(*(t for n,p,t in l))),len(set().union(*(t for n,p,t in r))),len(l),len(r)))
        print(json.dumps(dict(key=k,tag=tag,bound=bound,work=w,hard=hard,total=len(blocks),edges=edges),sort_keys=True))
