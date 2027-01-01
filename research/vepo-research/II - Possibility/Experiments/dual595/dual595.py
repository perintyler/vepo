from clear594 import *
from functools import reduce
def compact(dag,B,dual=False):
    new=Diagram(dag.n)
    @cache
    def rec(u):
        if u<2:return u^dual
        i,l,h=dag.nodes[u]
        if dual:l,h=h,l
        return new.make(i,rec(l),rec(h))
    b={t:rec(u) for t,u in B.items()}
    rec.cache_clear()
    return new,b

def residual(dag,u):
    S=0
    a=u
    while a>=2:
        i,l,h=dag.nodes[a]
        if h==1:S|=1<<(i-1)
        a=l
    @cache
    def rec(v):
        if v<2:return v
        i,l,h=dag.nodes[v]
        if S>>(i-1)&1:return rec(l)
        return dag.make(i,rec(l),rec(h))
    z=rec(u)
    rec.cache_clear()
    return S,z

def joint(dag,B):
    result=0
    for f in sorted(set(B.values())):
        if f>=2:
            s,z=residual(dag,f)
            result=dag.apply(result,z,True)
    return result

def delete(dag,f):
    @cache
    def rec(u):
        if u<2:return (0,1,0) if not u else (dag.n+1,0,0)
        i,l,h=dag.nodes[u]
        a,c,x=rec(l)
        b,d,y=rec(h)
        if a+1<b:return a+1,c,x|1<<(i-1)
        return b,d+c*(a+1==b),y
    ans=rec(f)
    print('deletion states',rec.cache_info().currsize)
    rec.cache_clear()
    return ans
def minimal(dag,f,w):
    def visit(u,b,s):
        w.charge('visit',1)
        if u==0 or b==1 or b==u:return
        if u==1:
            w.charge('output',1,150000)
            yield s
            return
        i,l,h=dag.nodes[u]
        j,a,c=dag.nodes[b]
        if j<i:
            yield from visit(u,a,s)
            return
        if j>i:a=c=b
        yield from visit(l,a,s)
        yield from visit(h,dag.apply(c,l,True),s|1<<(i-1))
    yield from visit(f,0,0)
def stats(dag,B,D):
    d,b=compact(dag,B,True)
    print('roots',len(b),len(set(b.values())),len(d.nodes))
    w=Work()
    H=spectrum(d,b,w)
    print('dual',sum(map(sum,H.values())),max(map(sum,H.values())),max(map(len,H.values()))-1,sorted(Counter(map(sum,H.values())).items())[:20])
    print('10411',[(k,n) for k,n in enumerate(H[10411]) if n])
    if sum(map(sum,H.values()))<100000:
        d.ops.clear()
        pool=set()
        allpool=set()
        for t,u in b.items():
            M=list(minimal(d,u,w))
            assert len(M)==sum(H[t])
            allpool.update(M)
            if len(M)>1:pool.update(v for v in M if v.bit_count()>1)
            a=1
            for mask in M:
                c=0
                for k in sorted(bits(mask),reverse=True):
                    w.charge('literal',1)
                    c=dag.make(k+1,c,1)
                a=dag.apply(a,c)
            assert a==B[t]
        print('rebuilt',len(allpool),len(pool),dict(w),len(d.nodes),len(d.ops),len(dag.nodes),len(dag.ops))

def erase(dag,B,D):
    dag,B=compact(dag,B)
    try:
        f=joint(dag,B)
        n,c,x=delete(dag,f)
        print('erase',n,c,[D[i] for i in bits(x)])
        while f>=2:
            i,l,h=dag.nodes[f]
            f=l if x>>(i-1)&1 else h
        assert f==0
    finally:print('erasure graph',len(dag.nodes),len(dag.ops))

def main():
    p,D,A,rows,dag,B=derived()
    dag.ops.clear()
    dag,B=compact(dag,B)
    P={t:f for t,f in B.items() if pay<=t<TRUE}
    print('live',len(dag.nodes),len(set(B.values())))
    stats(dag,P,D)
    erase(dag,P,D)
    erase(dag,B,D)
if __name__=='__main__':main()
