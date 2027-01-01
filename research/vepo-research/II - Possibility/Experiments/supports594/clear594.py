from support594 import *
from guarded_reach import Diagram
def solve(rows,units,w):
    pins,_=simplify_units(rows+[(t,) for L in units for t in L],w)
    pins.add(TRUE)
    dag=Diagram(len(units))
    B=defaultdict(int)
    watch=defaultdict(list)
    q=deque()
    waiting=set()
    def add(t,z):
        assert t in pins
        a=dag.apply(B[t],z,True)
        if a!=B[t]:
            B[t]=a
            if t not in waiting:
                q.append(t)
                waiting.add(t)
    add(TRUE,1)
    for j,L in enumerate(units):
        for t in L:add(t,dag.literal(j+1))
    for c in rows:
        w.charge('orient',len(c))
        if TRUE in c:continue
        other=[i for i in c if -i not in pins]
        if len(other)!=1:continue
        t=other[0]
        H=tuple(sorted({-i for i in c if i!=t}))
        if not H:add(t,1)
        for i in H:watch[i].append((H,t))
    try:
        while q:
            j=q.popleft()
            waiting.remove(j)
            w.charge('events',len(watch[j]))
            for H,t in watch[j]:
                if B[t]==1 or not all(B[i] for i in H):continue
                h=1
                for i in H:h=dag.apply(h,B[i])
                add(t,h)
    finally:print('bdd',len(B),len(dag.nodes),len(dag.ops),dict(w))
    assert pins=={i for i,x in B.items() if x}
    return dag,dict(B)
def spectrum(dag,B,w):
    @cache
    def hist(f,ban):
        w.charge('states',1,200000)
        if f==0 or ban==1 or ban==f:return ()
        if f==1:return (1,)
        i,l,h=dag.nodes[f]
        j,a,b=dag.nodes[ban]
        if j<i:return hist(f,a)
        if j>i:a=b=ban
        x=hist(l,a)
        y=hist(h,dag.apply(b,l,True))
        v=list(x)+[0]*max(0,len(y)+1-len(x))
        w.charge('bins',len(v),400000)
        for i,count in enumerate(y):v[i+1]+=count
        while v and v[-1]==0:v.pop()
        return tuple(v)
    try:return {t:hist(f,0) for t,f in B.items()}
    finally:
        print('hist',len(dag.nodes),len(dag.ops),hist.cache_info(),dict(w))
        hist.cache_clear()
def derived():
    p,R,C,J,H,ix,_=cached()
    A,rows,G=theory(p,C,ix)
    D=sorted(j for j in H if R[1].target[j])
    L=[p.chunks[j][2:4] for j in D]
    dag,B=solve(rows,L,Work())
    return p,D,A,rows,dag,B
def main():
    p,D,A,rows,dag,B=derived()
    w=Work()
    rng=Random(594)
    tests=[[],D]+[[j] for j in D]+[[j for j in D if rng.randrange(12)<d] for d in [1,3,6,10] for _ in range(100)]
    tests.extend([[j,k] for j in [198,402,1425,1426,1431] for k in [1591,1601,1605]])
    Z=propagate(p.chunks,tests,rows,w)
    columns=[0]+[sum(1<<i for i,S in enumerate(tests) if j in S) for j in D]
    val=[0,(1<<len(tests))-1]
    for i,l,h in dag.nodes[2:]:val.append(val[l]&~columns[i]|val[h]&columns[i])
    assert Z.keys()<=B.keys()
    assert all(val[f]==Z.get(t,0) for t,f in B.items())
    print('samples',len(tests),dict(w))
    dag.ops.clear()
    F=spectrum(dag,B,w)
    print('total supports',sum(sum(a) for a in F.values()))
    for name,S in [('physical',{t for t in B if abs(t)<pay}),('payment',{t for t in B if pay<=t<TRUE})]:
        H=Counter()
        for t in S:
            H.update({i:c for i,c in enumerate(F[t]) if c})
        print(name,len(S),sorted(H.items()),sum(len(F[t])>2 for t in S))
        print('top',sorted([(sum(F[t]),t,F[t]) for t in S],reverse=True)[:5])
    for i,(j,k) in enumerate(tests[-15:],len(tests)-15):
        print('joint',j,k,sorted(t-pay for t in B if pay<=t<TRUE and val[B[t]]>>i&1 and not val[B[t]]>>(2+D.index(j))&1 and not val[B[t]]>>(2+D.index(k))&1))
if __name__=='__main__':main()
