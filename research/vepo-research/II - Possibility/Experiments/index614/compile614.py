from part613 import *
from circuit614 import Graph
from ordinal_diagram import min_fill
from guarded_reach import Diagram
from caller_diagrams import inverter
from math import log2
def fiber(net,V,C,D,exact,w,transpose=1000000,reverse=False):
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
    for label,(a,b) in D.items():
        u=d.apply(lit(a),lit(b))
        assert exact
        store({u:net.lit(label,True),inv(u):net.lit(label,False)})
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
            sizes=sorted(map(len,work[i]))
            if (len(sizes)>1 and sizes[-1]*sizes[-2]>transpose) or (transpose<0 and sum(map(len,work.values()))>=2):
                H=[R for family in work.values() for R in family]
                root=1
                for R in sorted(H,key=len):
                    u=0
                    for t in R:u=d.apply(u,t,True)
                    root=d.apply(root,u)
                @cache
                def count(u):
                    if u<2:return u
                    j,l,h=d.nodes[u]
                    return (count(l)<<(d.nodes[l][0]-j-1))+(count(h)<<(d.nodes[h][0]-j-1))
                count_all=count(root)<<(d.nodes[root][0]-i)
                print('remaining',i,len(O)-i+1,'models',count_all,'families',Counter(map(len,H)))
                assert count_all<=100000
                values=[]
                def walk(t,n,x):
                    if not t:return
                    if n>len(O):
                        values.append(x)
                        return
                    w.charge('visit',1)
                    j,l,h=d.nodes[t]
                    walk(l if j==n else t,n+1,x)
                    walk(h if j==n else t,n+1,x|(1<<(n-i)))
                walk(root,i,0)
                assert len(values)==count_all
                U=(1<<count_all)-1
                stride=(count_all+63)//64
                columns=[sum(1<<k for k,x in enumerate(values) if x>>b&1) for b in range(len(O)-i+1)]
                def compile_column(R):
                    @cache
                    def col(u):
                        if u<2:return U if u else 0
                        w.charge('vector',stride)
                        n,l,h=d.nodes[u]
                        t=columns[n-i]
                        return (col(l)&~t)|(col(h)&t)
                    counts=defaultdict(list)
                    for u,v in R.items():
                        if col.cache_info().currsize*stride>260000:col.cache_clear()
                        z=col(u)
                        if z:counts[z].append(v)
                    col.cache_clear()
                    return net.merge(counts)
                L=sorted(H,key=len)
                X=Counter({U:1})
                for R in L[:-2]:
                    B=compile_column(R)
                    if len(B)==1:
                        assert U in B
                        for z in X:X[z]=net.times(X[z],B[U])
                        continue
                    w.charge('factor',len(B)*len(X))
                    Y=defaultdict(list)
                    for u,a in X.items():
                        for v,b in B.items():
                            if u&v:
                                if (len(Y)+len(X)+1)*stride>1500000:raise OverflowError('small')
                                Y[u&v].append(net.times(a,b))
                    print('small',len(B),len(X),len(Y),min(t.bit_count() for t in Y),max(t.bit_count() for t in Y))
                    if (len(X)+len(Y))*stride>1500000:raise OverflowError('small')
                    X=net.merge(Y)
                Y=X
                print("coalesced",len(Y),sum(x.bit_count() for x in Y))
                def positions(mask):
                    while mask:
                        bit=mask&-mask
                        yield bit.bit_length()-1
                        mask-=bit
                patterns=[(tuple(positions(k)),a) for k,a in Y.items()]
                X.clear()
                Y.clear()
                def postings(R):
                    s=0
                    for u in R:s|=d.supports[u]>>(i-1)
                    distinct=sorted({x&s for x in values})
                    ids={x:k for k,x in enumerate(distinct)}
                    columns=[sum(1<<k for k,x in enumerate(distinct) if x>>b&1) for b in range(len(O)-i+1)]
                    all_bits=(1<<len(ids))-1
                    words=(len(ids)+63)//64
                    w.charge('post_words',len(distinct)*((len(R)+63)//64),800000)
                    P=[0]*len(ids)
                    def vector(u):
                        if u<2:return all_bits if u else 0
                        if u not in tab:
                            w.charge('lanes',words)
                            if words*len(tab)>950000:raise OverflowError('block')
                            n,l,h=d.nodes[u]
                            t=columns[n-i]
                            tab[u]=(vector(l)&~t)|(vector(h)&t)
                        return tab[u]
                    tab={}
                    for j,u in enumerate(R):
                        if words*len(tab)>600000:tab.clear()
                        t=vector(u)
                        w.charge('hits',t.bit_count())
                        for k in positions(t):P[k]|=1<<j
                    tab.clear()
                    print('posting work',len(R),len(ids),w['hits'],w['lanes'])
                    return [P[ids[x&s]] for x in values],list(R.values())
                left,prices=postings(L[-2])
                right,gains=postings(L[-1])
                if reverse:left,prices,right,gains=right,gains,left,prices
                def summer(weights):
                    @cache
                    def size(t):
                        w.charge('weight',t.bit_count())
                        w.charge('weight_words',(t.bit_length()+63)//64,500000)
                        return net.plus(weights[k] for k in positions(t))
                    return size
                first,second=summer(prices),summer(gains)
                total=[]
                for S,a in patterns:
                    available=0
                    for k in S:available|=left[k]
                    classes={0:available}
                    for k in S:
                        new=defaultdict(int)
                        w.charge('partition',len(classes))
                        for z,p in classes.items():
                            if p&left[k]:new[z|right[k]]|=p&left[k]
                            if p&~left[k]:new[z]|=p&~left[k]
                        classes=new
                    assert 0 not in classes
                    total.append(net.times(a,net.plus(net.times(first(p),second(z)) for z,p in classes.items())))
                first.cache_clear()
                second.cache_clear()
                return net.plus(total)
            L=sorted(work.pop(i),key=len)
            support=0
            for R in L:
                for u in R:support|=d.supports[u]
            assert not support&~masks[i]
            context=restrict(feasible[i],support)
            M={context:1}
            for R in L:
                w.charge('join',len(M)*len(R),2000000)
                A=defaultdict(list)
                for u,a in M.items():
                    if len(d.ops)>180000:
                        w.charge("apply",len(d.ops))
                        d.ops.clear()
                    for v,b in R.items():
                        z=d.apply(u,v)
                        if z:A[z].append(net.times(a,b))
                M=net.merge(A)
                w['product']=max(w['product'],len(M))
                if len(M)>50000:raise OverflowError('histogram')
            Y=defaultdict(list)
            for u,a in M.items():
                k,l,h=d.nodes[u]
                Y[d.apply(l,h,True) if k==i else u].append(a)
            store(net.merge(Y))
        from math import prod
        result=net.times(*(A[1] for A in work[len(O)+1]))
        return result
    finally:
        w.charge("apply",len(d.ops))
        print('end',i,j,len(d.nodes),len(d.ops))
def build(V,C,D,w,limit=40,transpose=1000000):
    Q,A=project(V,C,D,w,True,limit)
    Z={abs(t) for r in Q for t in r}|{offset+j for j in D}
    M={j:(offset+j,TRUE) for j in D}
    net=Graph()
    try:
        root=fiber(net,Z,list(Q),M,True,w,transpose)
        assert net.scope[root]==sum(1<<j for j in D)
        return net,root
    finally:print('size',len(net.nodes),net.arcs)
if __name__=='__main__':
    V,C,D,L,N=inputs()
    w=Work()
    try:
        net,root=build(V,C,D,w)
        print('count',net.report(root))
    finally:print('work',dict(w))
