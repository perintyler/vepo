from observer640 import *
from ordinal_diagram import Diagram as Scalar,min_fill,ONE,ZERO
from price_pruning import simplify_prices
from math import prod
from collections import Counter
import gc

class Limited(Scalar):
    def mk(self,v,a,b):
        if len(self.nodes)>=150000:raise OverflowError('nodes')
        return super().mk(v,a,b)
def normalize(F):
    rows=set()
    for c in F:
        if TRUE in c or any(-t in c for t in c):continue
        terms=set(c)-{-TRUE}
        assert terms
        rows.add(tuple(sorted(terms)))
    return sorted(rows)
def order(V,C,w):
    graph={i:set() for i in V}
    for row in C:
        A=scope(row)
        for i in A:graph[i].update(A-{i})
    O,W=min_fill(graph,w)
    w['width']=max(W)
    return O
def eliminate_prefix(V,C,O,m,w):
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

def classify(q,O,m,dag,edges,w):
    rank={v:i for i,v in enumerate(O)}
    assert all(rank[i]>=m for i in q.U)
    N=len(O)
    def goto(start,items,u):
        scale=1
        ids=[]
        w.charge('step',len(items))
        for d,j in items:
            if not d:return {}
            scale*=d
            if j:ids.append(j)
        i=q.nodes[u][0]
        level=rank[i] if i else N
        if ids:level=min(level,min(dag.nodes[j][0] for j in ids))
        assert level>=start
        scale<<=level-start
        return {k:scale*v for k,v in rec(level,tuple(sorted(ids)),u).items()}
    @cache
    def rec(level,ids,u):
        w.charge('states',1,200000)
        w.charge('cells',len(ids)+1,2000000)
        i,a,b=q.nodes[u]
        if level==N:
            assert not ids and not i
            return {a:1}
        result=Counter()
        for side in (0,1):
            child=(a,b)[side] if i==O[level] else u
            edges=[dag.branch((1,j),level,side) for j in ids]
            result.update(goto(level+1,edges,child))
        w.charge('cells',len(result),2000000)
        return result
    try:return goto(m,edges,q.root)
    finally:rec.cache_clear()
def solve(V,F,q,w,h,tail=None):
    C=normalize(F)
    O=order(V,C,w)
    if q is None:
        dag,edges=eliminate_prefix(V,C,O,len(O),w)
        assert len(edges)==1 and edges[0][1]==0
        return edges[0][0]
    freq=Counter(abs(t) for row in C for t in row)
    extra=set(O[-(w['width']+1):])-q.U if tail is None else set(O[-tail:])-q.U if tail else set()
    P=[t for t in O if t not in extra|q.U]
    m=len(P)
    O=P+sorted(extra,key=lambda t:(-freq[t],t))+sorted(q.U)
    assert len(O)==len(V)
    w['suffix']=len(O)-m
    dag,edges=eliminate_prefix(V,C,O,m,w)
    h['factors']=len(edges)
    result=classify(q,O,m,dag,edges,h)
    assert all(z and z[2]>=0 for z in result)
    return result
def run():
    for p,V,F,G,D in each():
        for mode in ['baseline','joint']:
            gc.collect()
            w,h=Work(),Work()
            try:
                q=observed(V,F,G,D,Work()) if mode=='joint' else None
                result=solve(V,F,q,w,h)
                print('result',*p,mode,result)
            except (OverflowError,RecursionError) as exc:print('limit',*p,mode,str(exc))
            print('work',*p,mode,dict(w),dict(h))
if __name__=='__main__':run()
