from part613 import *
from ordinal_diagram import min_fill
from guarded_reach import Diagram
from caller_diagrams import inverter
from math import log2
def compatible(d,M,R,w):
    reserved=len(M)*len(R)
    if reserved<=30000:
        for u,a in M.items():
            for v,b in R.items():yield u,v,a*b
        return
    if len(M)>len(R):M,R=R,M
    A,B=list(M),list(R)
    matches=[0]*len(A)
    lanes=(len(B)+63)//64
    w.charge("words",lanes*len(A),2000000)
    def rec(X,Y):
        w.charge("unify",len(X)+len(Y))
        i=min(d.nodes[u][0] for u in X)
        j=min(d.nodes[u][0] for u in Y)
        if i>d.n or j>d.n:
            all_y=0
            for z in Y.values():all_y|=z
            for k in X.values():
                while k:
                    bit=k&-k
                    matches[bit.bit_length()-1]|=all_y
                    k-=bit
                    w.charge('expand',1)
            return
        def divide(A,k):
            T=defaultdict(int)
            for u,bits in A.items():
                v=d.nodes[u][k] if d.nodes[u][0]==min(i,j) else u
                if v:T[v]|=bits
            return T
        for k in (1,2):
            a,b=divide(X,k),divide(Y,k)
            if a and b:rec(a,b)
    rec({u:1<<k for k,u in enumerate(A)},{v:1<<k for k,v in enumerate(B)})
    size=sum(t.bit_count() for t in matches)
    print('index',len(A),len(B),reserved,size)
    w.charge('output',size,2000000)
    for u,k in zip(A,matches):
        while k:
            bit=k&-k
            v=B[bit.bit_length()-1]
            yield u,v,M[u]*R[v]
            k-=bit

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
    from functools import cache
    def restrict(u,mask):
        @cache
        def visit(v):
            if v<2 or not d.supports[v]&~mask:return v
            k,l,h=d.nodes[v]
            a,b=visit(l),visit(h)
            return d.make(k,a,b) if (mask>>(k-1))&1 else d.apply(a,b,True)
        result=visit(u)
        visit.cache_clear()
        return result
    buckets=defaultdict(list)
    for u in hard:buckets[d.nodes[u][0]].append((d.supports[u],u))
    parents={}
    upward={}
    masks={}
    for i in range(1,len(O)+1):
        U=1<<(i-1)
        z=1
        for S,u in buckets.pop(i,[]):
            U|=S
            z=d.apply(z,u)
        upward[i]=z
        masks[i]=U
        S=U^(1<<(i-1))
        if S:
            p=(S&-S).bit_length()
            parents[i]=p
            buckets[p].append((S,restrict(z,S)))
    feasible={}
    for i in range(len(O),0,-1):
        down=restrict(feasible[parents[i]],masks[i]) if i in parents else 1
        feasible[i]=d.apply(upward[i],down)
        assert feasible[i]
    print('calibrated',len(d.nodes),len(d.ops))
    for a,b in D.values():
        u=d.apply(lit(a),lit(b))
        store(Counter([u,inv(u) if exact else 1]))
    try:
        for i,j in enumerate(O,1):
            if i not in work:continue
            if len(d.nodes)>40000:
                from caller_diagrams import compact
                w.charge("apply",len(d.ops))
                w.charge("nodes",len(d.nodes))
                inv.cache_clear()
                roots={u:u for family in work.values() for h in family for u in h}
                roots.update({v:v for k,v in feasible.items() if k>=i})
                old=len(d.nodes)
                if old>100000:raise OverflowError("live")
                d,Z=compact(d,roots)
                feasible={k:Z[v] for k,v in feasible.items() if k>=i}
                for k in work:
                    work[k]=[{Z[t]:a for t,a in h.items()} for h in work[k]]
                print('gc',i,old,len(d.nodes))
            L=sorted(work.pop(i),key=len)
            support=0
            for R in L:
                for u in R:support|=d.supports[u]
            assert not support&~masks[i]
            context=restrict(feasible[i],support)
            M={context:1}
            for R in L:
                A=Counter()
                for u,v,weight in compatible(d,M,R,w):
                    w.charge('join',1,2000000)
                    if len(d.ops)>180000:
                        w.charge("apply",len(d.ops))
                        d.ops.clear()
                    z=d.apply(u,v)
                    if z:A[z]+=weight
                    if len(A)>50000:raise OverflowError('histogram')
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
