from profile641 import *
from tiny640 import completed
def cofactor(q,fixed):
    values={abs(t):t>0 for t in fixed}
    z=Query()
    @cache
    def visit(u):
        i,a,b=q.nodes[u]
        if not i:return z.make(0,a,None)
        if i in values:return visit(b if values[i] else a)
        return z.make(i,visit(a),visit(b))
    z.root=visit(q.root)
    visit.cache_clear()
    return z
def leaf(X,T,H,O,q,w,h):
    P=[i for i in O if i not in q.U]
    N=P+sorted(q.U)
    assert len(N)==len(X)
    dag,edges=eliminate_signed(X,T,N,len(P),w,H)
    result=classify(q,N,len(P),dag,edges,h)
    out=Counter({k:v for k,v in result.items() if v})
    assert all(z and z[2]>=0 and v>0 for z,v in out.items())
    return out
def compute(V,C,q,w,h,limit=21,force=0,verbose=False):
    def branch(V,C,q,path):
        state=simplify_units(C,w)
        if not state:return Counter()
        fixed,R=state
        q=cofactor(q,fixed)
        V=V-set(map(abs,fixed))
        R=normalize(R)
        X,T,H=signed(V,R)
        w['width']=0
        O=order(X,T,w) if X else []
        width=w['width']
        if R and (width>limit or len(path)<force):
            w.charge('splits',1,63)
            deg=Counter(abs(t) for row in R for t in row)
            i=min(deg,key=lambda t:(-deg[t],t))
            return branch(V,R+[(i,)],q,path+[i])+branch(V,R+[(-i,)],q,path+[-i])
        w.charge('leaves',1,64)
        start=w['nodes']
        if verbose:print('leaf',path,width,len(X),len(q.U),start)
        return leaf(X,T,H,O,q,w,h)
    return branch(V,reduced(V,C),q,[])
def challenge():
    # Sol's four-bit gate, with the sole negative correction at the all-zero address.
    for n in (4,5,7):
        q=Query()
        def make(i,v):
            if i>n:return q.make(0,(v,1,0),None)
            return q.make(i,make(i+1,2*v),make(i+1,2*v+1))
        q.root=make(1,0)
        V=set(range(1,n+1))
        F=[tuple(sorted(V))]
        for k in [0,1]:
            z=compute(V,F,q,Work(),Work(),force=k)
            assert z==Counter((i,1,0) for i in range(1,1<<n))
    print('challenge',n)
def run():
    challenge()
    expected=completed(str(Path(__file__).parent.parent/'mass640/signed.log'))
    for p,V,F,G,D in each():
        gc.collect()
        w,h=Work(),Work()
        try:
            q=observed(V,F,G,D,Work())
            print('start',p)
            out=compute(V,F,q,w,h,force=int(len(V)<1000),verbose=True)
            if (p,'joint') in expected:assert out==expected[p,'joint']
            print('result',*p,'joint',dict(out))
        except (OverflowError,RecursionError) as exc:print('limit',*p,str(exc))
        print('work',*p,dict(w),dict(h))
if __name__=='__main__':run()
