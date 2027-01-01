from product640 import *
def eliminate_signed(V,C,O,m,w,negative):
    rank={i:k for k,i in enumerate(O)}
    assert set(rank)==V
    dag=Limited(w)
    pool=defaultdict(list)
    for c in C:
        z=ZERO
        for x in sorted(c,key=lambda t:-rank[abs(t)]):
            i=rank[abs(x)]
            z=dag.mk(i,z,ONE) if x>0 else dag.mk(i,ONE,z)
        pool[min(rank[abs(t)] for t in c)].append(z)
    for i in sorted(negative):pool[rank[i]].append(dag.mk(rank[i],ONE,(-1,0)))
    scale=1
    for i in range(m):
        w['step']=i
        z=ONE
        for u in pool.pop(i,[]):
            z=dag.apply(True,z,u)
        z=dag.remove(z,i)
        if z[1]:pool[dag.nodes[z[1]][0]].append(z)
        else:scale*=z[0]
        if len(dag.nodes)>=65000 or len(dag.memo)>=150000:
            batch={k:[(None,edge) for edge in edges] for k,edges in pool.items()}
            dag.collect(batch)
            pool=defaultdict(list,{k:[edge for _,edge in edges] for k,edges in batch.items()})
    return dag,[(scale,0)]+[edge for row in pool.values() for edge in row]


def algebra(V,F,q,w,h,cut=3):
    C=simplify_prices(normalize(F),[],w)[0]
    T=[]
    H=set()
    for c in C:
        if len(c)<=cut:T.append(c)
        else:
            i=max(V)+1+len(H)
            H.add(i)
            T.extend((-i,-t) for t in c)
    X=V|H
    O=order(X,T,w)
    if q is None:
        dag,edges=eliminate_signed(X,T,O,len(O),w,H)
        assert len(edges)==1 and edges[0][1]==0
        return edges[0][0]
    P=[i for i in O if i not in q.U]
    N=P+sorted(q.U)
    dag,edges=eliminate_signed(X,T,N,len(P),w,H)
    result=classify(q,N,len(P),dag,edges,h)
    result={k:v for k,v in result.items() if v}
    assert all(z and z[2]>=0 and v>0 for z,v in result.items())
    return result
if __name__=='__main__':
    for p,V,F,G,D in each():
        for mode in ['baseline','joint']:
            gc.collect()
            w,h=Work(),Work()
            try:
                q=observed(V,F,G,D,Work()) if mode=='joint' else None
                result=algebra(V,F,q,w,h)
                print('result',*p,mode,result)
            except (OverflowError,RecursionError) as exc:print('limit',*p,mode,str(exc))
            print('work',*p,mode,dict(w),dict(h))
