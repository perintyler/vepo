from graphlib import TopologicalSorter
from itertools import product
count=0
def tick(n=1):
    global count
    assert count+n<=650000
    count+=n
def build(n,L):
    N=n*n
    starts=[2+(L+2)*i for i in range(N)]
    ends=[x+L-1 for x in starts]
    h=ends[-1]+2
    core=['x'+str(i) for i in range(n)]
    z='z'
    nodes=core+[z]
    arcs=[(x,y,0,h) for x,y in zip(core,core[1:])]
    for d,(s,t) in enumerate([(core[-1],z),(z,core[0])]):
        def name(label,i):return str(d)+label+str(i)
        for i in range(n):
            nodes.extend(name(x,i) for x in 'abcuv')
            l=starts[n*i];r=ends[n*i+n-1]
            a,c,u,v=[name(x,i) for x in 'acuv']
            arcs.extend([(s,u,l,h),(u,a,0,r),(c,v,l,h),(v,t,0,r)])
            for j in range(n):
                if (n*i+j)%2!=d:continue
                b=name('b',j)
                arcs.extend([(a,b,0,ends[n*i+j]),(b,c,starts[n*i+j],h)])
    assert all(l==0 or r==h for _,_,l,r in arcs)
    assert len(nodes)==11*n+1
    def active(g):
        return {(x,y) for x,y,l,r in arcs if l<=g<=r}
    def test(E,g,cut):
        tick()
        dag=TopologicalSorter()
        pred={x:set() for x in nodes}
        for x in nodes:dag.add(x)
        for x,y in sorted(E):dag.add(y,x);pred[y].add(x)
        w=tuple(dag.static_order())
        anc={}
        for x in w:
            anc[x]=set(pred[x])
            for y in pred[x]:anc[x].update(anc[y])
        flags=[d%2 for d,(l,r) in enumerate(zip(starts,ends)) if l<=g<=r+cut]
        assert len(flags)<=1
        assert (core[-1] in anc[z])==(0 in flags)
        assert (z in anc[core[0]])==(1 in flags)
        assert all(w.index(x)<w.index(y) for x,y in E)
        return w
    for g in range(h+1):
        G=active(g)
        test(G,g,0)
        if g>0:
            w=test(active(g-1)|G,g,1)
            # Before crossing, place all actions in this topological order left
            # of checkpoint g. The checkpoint can move left across the entire list.
            tick(len(w)+1)
    print(n,L,h,len(nodes),len(arcs),N*(n-1)*L,2*(n+L-1))
for n in (2,3,4,6,8,10):
    for L in (1,n):build(n,L)

# Independent bound on possible split coverage using just the compressed core
# and z. Each observed prefix obeys the whole directed path of implications.
for n,L in [(2,2),(3,1),(3,2)]:
    starts=[2+(L+2)*i for i in range(n*n)]
    selected={g:j for j,x in enumerate(starts) for g in range(x,x+L)}
    h=max(selected)+2
    best=0
    from itertools import combinations_with_replacement
    for q in combinations_with_replacement(range(h+1),n):
        for t in range(h+1):
            tick()
            # z and all core values at each selected gap must admit a linear extension
            if any((t<=g and q[-1]>g or t<g and q[-1]>=g) if row%2==0 else
                   (q[0]<=g and t>g or q[0]<g and t>=g) for g,row in selected.items()):continue
            hits=[(g,i) for g in selected for i in range(n-1) if q[i]<=g<=q[i+1]]
            assert len({selected[g] for g,i in hits})<=2
            best=max(best,len(hits))
            assert best<=2*(n+L-1)
    print('core upper',n,L,best)
print(count)
