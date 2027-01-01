from part613 import *
from ordinal_diagram import min_fill
from guarded_reach import Diagram
from caller_diagrams import inverter
from math import log2
def fiber(V,C,D,exact,w):
    G={i:set() for i in V}
    for r in C+list(D.values()):
        s=set(map(abs,r))-{TRUE}
        for t in s:G[t].update(s-{t})
    O,H=min_fill(G,w)
    rank={j:i+1 for i,j in enumerate(O)}
    d=Diagram(len(O))
    inv=inverter(d)
    def lit(t):
        if abs(t)==TRUE:return int(t>0)
        return d.literal(rank[t] if t>0 else -rank[-t])
    work=defaultdict(list)
    def store(M):
        M.pop(0,None)
        assert M
        w.charge('states',len(M),200000)
        w['peak']=max(w['peak'],len(M))
        work[min(d.nodes[u][0] for u in M)].append(M)
    for c in C:
        u=0
        for t in c:u=d.apply(u,lit(t),True)
        store({u:1})
    hard=[u for group in work.values() for M in group for u in M]
    for a,b in D.values():
        u=d.apply(lit(a),lit(b))
        store(Counter([u,inv(u) if exact else 1]))
    try:
        for i,j in enumerate(O,1):
            if i not in work:continue
            L=sorted(work.pop(i),key=len)
            support=0
            for R in L:
                for u in R:support|=d.supports[u]
            context=1
            w.charge('filter',len(hard))
            for u in hard:
                if not d.supports[u]&~support:context=d.apply(context,u)
            M={context:1}
            for R in L:
                w.charge('join',len(M)*len(R),2000000)
                A=Counter()
                for u,a in M.items():
                    if len(d.ops)>180000:
                        w.charge("apply",len(d.ops))
                        d.ops.clear()
                    for v,b in R.items():
                        z=d.apply(u,v)
                        if z:A[z]+=a*b
                M=A
                w['product']=max(w['product'],len(M))
                if len(M)>50000:raise OverflowError('histogram')
            Y=Counter()
            for u,a in M.items():
                k,l,h=d.nodes[u]
                Y[d.apply(l,h,True) if k==i else u]+=a
            store(Y)
        from math import prod
        result=prod(A[1] for A in work[len(O)+1])
        return result
    finally:
        w.charge("apply",len(d.ops))
        print('end',i,j,len(d.nodes),len(d.ops))
def run(exact,limit):
    V,C,D,L,N=inputs()
    w=Work()
    Q,A=project(V,C,D,w,exact,limit)
    Z={abs(t) for r in Q for t in r}|{offset+j for j in D}
    M={j:(offset+j,TRUE) for j in D}
    v=Work()
    try:
        n=fiber(Z,list(Q),M,True,v)
        print('count',exact,n,log2(n))
    finally:print('work',dict(w),dict(v))
if __name__=='__main__':
    run(True,40)
