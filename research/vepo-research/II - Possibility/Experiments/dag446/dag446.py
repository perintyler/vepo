from program446 import *
class Ordered(DAG):
    def add(self,i,children):return super().add(i,sorted(children))
def compile_dag(ts,spec,trie):
    dag=Ordered()
    ports={}
    scores={}
    for k,n,d,options in spec:
        t=ts[n]
        roots=[]
        costs=[]
        for pair,(u,v) in options:
            if roots and (trie or pair==options[0][0]):
                roots.append(roots[0])
                costs.append(costs[0])
            else:
                q=build(t,dag,d,u,v,trie)
                cost=check(t,d,dag,q)
                assert trie or cost==pair,(k,n,cost,pair)
                roots.append(q)
                costs.append(cost)
        ports[k,n]=tuple(roots)
        scores[k,n]=tuple(costs)
    return dag,ports,scores
def profile(ts,x,L,scores):
    parts=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in parts],L) for i in range(2)]
    mid=product_min([[evaluate(f,1,1) for f in per_length(t,L)] for t in ts.values()],L)
    selected={}
    stats=[]
    for k,s in enumerate([None]+x):
        for n in ([len(s)] if s else ts):
            selected[n]=scores[k,n]
        stats.append((sum(z[0][0] for z in selected.values())-a[k],
                      sum(z[1][1] for z in selected.values())-b[k],
                      max(sum(sum(z[j]) for z in selected.values())-mid[k] for j in (0,1))))
    peak=tuple(map(max,zip(*stats)))
    print("peaks",peak)
    return peak
def main():
    ts,order,L=load()
    x=get("joint438")
    assert sorted(x)==sorted(order)
    for t in ts.values():prepare(t)
    spec=list(designs(ts,x,L))
    for mode in [True,False]:
        dag,ports,scores=compile_dag(ts,spec,mode)
        print("trie",mode,len(ports),sum(a!=b for a,b in ports.values()),dict(dag.L),flush=True)
        peak=profile(ts,x,L,scores)
        if not mode:assert max(peak[0],peak[1],peak[2]/2)==758
    print("work",dict(L))
if __name__=="__main__":main()
