"""Decouple review ownership from conservative landing waves."""
from plan import *
import sys

def order_packets(c,groups):
    # Exact minimum backwards precedence links in any reading permutation.
    # DP on subsets. Tie-break on packet id. Opaque packet is a separate gate.
    labels=labelof(groups)
    n=len(groups)-bool(c.blocked)
    out=[[0]*n for _ in range(n)]
    for u,v in c.arcs:
        if labels[u]!=labels[v]:out[labels[u]][labels[v]]+=1
    d={0:(0,())}
    for s in range(1,1<<n):
        best=None
        for i in range(n):
            if not (1<<i)&s:continue
            prev=s^(1<<i)
            cost=sum(out[i][j] for j in range(n) if prev&(1<<j))
            val=d[prev][0]+cost,d[prev][1]+(i,)
            best=min(best,val) if best else val
        d[s]=best
    return d[(1<<n)-1]

def landing_order(c,groups,rank):
    # Contract matching tests, then all directed cycles. Choose a deterministic
    # linear extension, finishing a packet when possible before opening another.
    labels=labelof(groups)
    items=bundles(c)
    ix={p:i for i,item in enumerate(items) for p in item}
    graph=nx.DiGraph()
    graph.add_nodes_from(range(len(items)))
    graph.add_edges_from((ix[a],ix[b]) for a,b in c.arcs)
    dag=nx.condensation(graph)
    parts={i:sorted(p for j in obj['members'] for p in items[j]) for i,obj in dag.nodes(data=True)}
    order=[]
    while dag:
        choices=[i for i in dag if dag.in_degree(i)==0]
        def key(i):
            ranking=min(rank.index(labels[p]) for p in parts[i])
            return ranking,-dag.out_degree(i),parts[i]
        pick=min(choices,key=key)
        dag.remove_node(pick)
        order.append(parts[pick])
    return order

def cut_order(c,units,groups,n):
    # Exact interval segmentation of the selected order. Objective is the sum
    # of repeated review packets, cross-wave precedence and a load penalty.
    labels=labelof(groups)
    goal=mass(c,c.paths)/n
    cap=max(max(mass(c,u) for u in units),ceil(1.5*goal))
    dp={0:(0,[])}
    for _ in range(n):
        d={}
        for a,(cost,bounds) in dp.items():
            seen=set()
            size=0
            for b in range(a+1,len(units)+1):
                seen.update(units[b-1])
                size+=mass(c,units[b-1])
                if size>cap:break
                if size<goal*.5: continue
                involved=len({labels[x] for x in seen})
                cut=sum(p in seen and q not in seen for p,q in c.arcs)
                val=cost+2*involved+cut+8*(size/goal-1)**2
                if b not in d or val<d[b][0]:d[b]=val,bounds+[b]
        dp=d
    if len(units) not in dp:return None
    cost,bounds=dp[len(units)]
    waves=[sorted(p for u in units[a:b] for p in u) for a,b in zip([0]+bounds,bounds)]
    ix=labelof(waves)
    assert set(ix)==set(c.paths)
    assert all(ix[a]<=ix[b] for a,b in c.arcs)
    assert all(ix[a]==ix[b] for a,b in c.pairs)
    packets=[sorted({labels[p] for p in x}) for x in waves]
    return dict(cost=round(cost,3),cap=cap,waves=waves,packets=packets,effort=[mass(c,x) for x in waves],
                cross=sum(ix[p]!=ix[q] for p,q in c.arcs),
                revisits=sum(map(len,packets))-len(set(labels[p] for p in c.paths)))

def schedule(c,r):
    groups=r['groups']
    back,rank=order_packets(c,groups)
    units=landing_order(c,groups,rank)
    return dict(backwards=back,reading=rank,units=units,
                waves={str(k):cut_order(c,units,groups,k) for k in [3,4,5,6,8]},
                gate=c.blocked)

if __name__=='__main__':
    out=Path(sys.argv[1])
    runs=json.loads((out/'main-runs.json').read_text())
    c=Case(B,H)
    # Static view performed better than the integrated view on cuts and peak at sqrt(N).
    # Preserve a full-file default. Offer the independently composable split as a lens.
    r=runs['static-13']
    route=routing(c,r['groups'])
    r.update(schedule(c,r))
    r['optional_split']=dict(route=route,metrics=evaluate(c,r['groups'],route),landing=landing(c,r['groups'],route))
    save(out/'candidate.json',r)
    print(r['backwards'],r['reading'],r['landing'])
    print([u for u in r['units'] if len(u)>3])
    for k,val in r['waves'].items():
        print(k,val and {x:y for x,y in val.items() if x!='waves'})
