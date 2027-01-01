from cross602 import *
def projected(dag,Q,k,w,limit=130000):
    rnd=Random(602)
    factors=[rnd.randrange(2,10000) for i in range(dag.n+1)]
    low=[0,1]
    score=[0,1]
    suffix=(1<<dag.n)-(1<<k)
    for i,l,h in dag.nodes[2:]:
        low.append(low[l])
        score.append(score[l]+factors[i]*(score[h]-score[l]))
    root=tuple(sorted((u,a) for u,a in Q.items() if dag.supports[u]&suffix and dag.nodes[u][0]<=k))
    active={root}
    for i in range(1,k+1):
        if not any(dag.nodes[u][0]==i for u,a in root) and len(active)==1 and root in active:continue
        out=set()
        for q in sorted(active) if len(active)<100 else active:
            w.charge('check',len(q))
            if not any(dag.nodes[u][0]==i for u,a in q):
                out.add(q)
            else:
                w.charge('advance',2*len(q))
                for t in (1,2):
                    z=Counter()
                    for u,a in q:
                        v=dag.nodes[u][t] if dag.nodes[u][0]==i else u
                        if dag.supports[v]&suffix:z[v]+=a
                    out.add(tuple(sorted((v,a) for v,a in z.items() if a)))
            if len(out)>limit:raise OverflowError(i)
        active=out
        w['peak']=max(w['peak'],len(out))
    w.charge('evaluate',sum(map(len,active)))
    s={sum(a*(score[u]-low[u]) for u,a in q) for q in active}
    return len(active),len(s)
def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    try:print('project',projected(dag,Q,D.index(1325)+1,w))
    finally:print(dict(w))
if __name__=='__main__':main()
