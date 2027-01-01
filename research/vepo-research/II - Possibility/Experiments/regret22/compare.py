from real import *
from preference import _shift
n,r,e,seq=data()
m=Preferences(n,r,seq)
calls=m.base_calls
pins=calls
scans=0
for a,b in list(e)+[(-46,7),(-54,46),(-58,7),(0,0)]:
    c=Preferences(n,r+(((a,b),) if a else e),seq)
    cubes=[(a,),(b,)] if a else [tuple(q*i for pair,q in zip([(17,19),(57,59),(63,65)],signs) for i in pair) for signs in product((-1,1),repeat=3)]
    expected=m.loss(cubes)
    # Map only reachable nodes into the same namespace for histogram early exit.
    graph=m._m
    live={c._root[1]}
    for i in range(c._root[1],0,-1):
        if i in live: live.update(c._m.nodes[i][1:3])
    remap={0:(0,0)}
    for i in sorted(live-{0}):
        k,x,y,d=c._m.nodes[i]
        remap[i]=graph.node(k,remap[x],_shift(remap[y],d))
    graph.transitions=graph.peak=0
    observed=graph.histogram(m._root,_shift(remap[c._root[1]],c._root[0]))
    assert expected==observed and graph.transitions==m.last_work['transitions']
    while len(graph.nodes)>m.base_nodes:
        del graph.intern[graph.nodes.pop()]
        graph.bounds.pop()
    calls+=c.base_calls
    pins+=m.last_work['calls']
    scans+=graph.transitions
    print(a,b,'mapped',len(live)-1,'recompile',c.base_calls,'pin',m.last_work['calls'],'both traversals',graph.transitions)
print('inc base',calls,pins,'each plus',scans)
