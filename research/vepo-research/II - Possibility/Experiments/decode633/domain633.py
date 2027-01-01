from tree633 import *
import weighted_buckets as wb
def costs(o,x,T,code,roots,depths,w):
    rank={t:j for j,t in enumerate(o,1)}
    dag=wb.Diagram(len(o),w)
    total=wb.ZERO
    live=set()
    def reach(q):
        if q>=2 and q not in live:
            live.add(q)
            _,l,h=code.nodes[q]
            reach(l)
            reach(h)
    d,u=x
    @cache
    def add(p,r,q):
        if p==1:
            assert r==q==1
            return wb.ZERO
        w.charge("join",1)
        if add.cache_info().currsize>=199000:raise OverflowError('memo')
        j,l,h=d.nodes[p]
        def arms(z):
            k,a,b=dag.nodes[z]
            assert j<=k
            return (a,b) if k==j else ((z,0),(z,0))
        def follow(t,A,B):
            return wb.shift(add(t,A[0],B[0]),A[1]+B[1])
        a,b=arms(r)
        c,f=arms(q)
        if not l:return follow(h,b,f)
        if not h:return follow(l,a,c)
        return dag.make(j,follow(l,a,c),follow(h,b,f))
    for i,(K,A,B) in T.items():
        reach(roots[i])
        order=sorted(K,key=rank.get)
        top=0
        def expense(j,X):
            nonlocal top
            if j==len(order):
                w.charge('rows',1)
                v,c=code.eval(roots[i],X)
                if roots[i]>=2 and code.nodes[roots[i]][0]==i:c-=1
                index=sum(1<<a for a,b in enumerate(K) if X&b)
                if ((A|B)>>index)&1:
                    assert v==((B>>index)&1)
                    top=max(c,top)
                return 1,c
            t=order[j]
            return dag.make(rank[t],expense(j+1,X),expense(j+1,X|t))
        root=expense(0,0)
        assert top==depths[i]
        if root[0]==1:total=wb.shift(total,root[1])
        else:
            total=wb.shift(add(u,total[0],root[0]),total[1]+root[1])
            add.cache_clear()
        if len(dag.nodes)>60000:
            B={0:[total]}
            dag.compact(B,{})
            total=B[0][0]
    print("emitted",len(live),len(dag.nodes),len(dag.memo))
    d,u=x
    @cache
    def hist(p,q):
        if p==1:
            assert q==1
            return Counter({0:1})
        w.charge("states",1,200000)
        i,l,h=d.nodes[p]
        j,s,t=dag.nodes[q]
        assert i<=j
        if j>i:s=t=(q,0)
        out=Counter()
        for a,(b,c) in [(l,s),(h,t)]:
            if a:
                for k,n in hist(a,b).items():out[k+c]+=n
        w.charge('hist',len(out),2000000)
        return out
    counts=Counter({k+total[1]:n for k,n in hist(u,total[0]).items()})
    hist.cache_clear()
    assert sum(counts.values())==258928391271481344
    print("expenses",min(counts),max(counts),len(counts),sum(k*n for k,n in counts.items())/sum(counts.values()),sorted(counts.items()))
def test():
    left,right,key,W,o,x,y,target,prog,diag,seed,O=instance()
    T=tables(diag,seed,O,Work())
    code,roots,depths=compile_all(T)
    w=Work()
    try:costs(o,x,T,code,roots,depths,w)
    except OverflowError as exc:print('limit',exc)
    finally:print(dict(w))
    H,get,clear=compare(o,x,target,Work())
    for k,n in H.items():
        X=get(k,n//2)
        known=seed
        Y=0
        for i in O:
            known|=i
            v,c=code.eval(roots[i],known&X)
            Y|=v*i
        assert Y==evaluate(o,X,prog)[0]
        lift(left,key,X,w)
        lift(right,key,Y,w)
    clear()
    print("checked",len(H),dict(w))
if __name__=='__main__':test()
