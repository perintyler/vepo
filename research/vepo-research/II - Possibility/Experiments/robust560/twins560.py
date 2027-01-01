from opt559 import *
from affine_sweep import envelope
def allweights(G,cap,w):
    lo=sum(min(h for h,u,y in L) for L in G)
    hi=sum(max(h for h,u,y in L) for L in G)
    cells=hi-lo+1
    w.charge('cells',2*cells,400000)
    a=[None]*cells
    b=[None]*cells
    a[-lo]=(0,1,0)
    active=[-lo]
    for L in G:
        nxt=[]
        w.charge('updates',len(active)*len(L))
        for j in active:
            v,n,x=a[j]
            a[j]=None
            for h,u,y in L:
                assert u>=0
                if v+u>cap:continue
                k=j+h
                assert 0<=k<cells
                z=b[k]
                if z is None:nxt.append(k)
                if z is None or v+u<z[0]:b[k]=(v+u,n,x|y)
                elif v+u==z[0]:b[k]=(z[0],n+z[1],max(z[2],x|y))
        a,b=b,a
        active=nxt
        w['peak']=max(w['peak'],len(active))
    return {j+lo:a[j] for j in active}

def tail(table,jump,multiplier):
    cap=table[jump][0]
    counts=Counter()
    lines=[]
    for h,(v,n,x) in table.items():
        k=h-jump
        a=v+2*multiplier*max(-k,0)
        if a<=cap:
            counts[a,abs(k)]+=n
            lines.append((a,abs(k),x,0))
    starts,pieces=envelope(lines)
    return [(t,a,b,x,counts[a,b]) for t,(a,b,x,m) in zip(starts,pieces)]

def run():
    import rob560 as first
    p,r,z,N,dual,c,d,cap,free,fixed,V,R,B=prep()
    w=Work()
    G=list(local(p,r,z,c,d,fixed,V,R,B,w))
    price=r.lines[81][0]
    P=price*N
    assert P.denominator==1
    P=int(P)
    table=allweights(G,cap,w)
    print('weights',len(table),min(table),max(table),dict(w))
    S=tail(table,820,P)
    T=tail(first.allweights(G,cap,Work()),820,P)
    assert [a[:3]+a[4:] for a in T]==[a[:3]+a[4:] for a in S]
    assert S[1][3]!=T[1][3] and S[1][4]==2
    print('true_count',len(S)+80,'tie',list(bits(S[1][3]^T[1][3])))
    x=r.model(z,Work())
    L={u for _,_,_,u in r.lines}
    W=Work()
    for j,(t,a,b,y,n) in enumerate(S+[T[1]]):
        model={i:v^bool(y>>i&1) for i,v in x.items()}
        assert all(satisfies(cl,model) for cl in p.clauses)
        m=sum(1<<i for i,v in enumerate(labels(p.chunks,model)) if v!=r.target[i])
        delta=sum(d[i] for i in bits(m^z))-820
        assert b==abs(delta)
        assert a==sum(c[i] for i in bits(m^z))+P*(abs(delta)-delta)
        U=sum(b0*(p.a.total-v if present else v) for (*_,b0,v),present in zip(p.chunks,labels(p.chunks,model)))
        assert U*price.denominator+P*b==dual+a
        print('line',j,float(price+t/N),delta,n,m in L,y.bit_count(),a/N)
        if j==0:assert m==r.lines[80][3]
        if j in (1,3):
            assert r.model(m,W)==model
            full=lift(p.a.atlas,{i:model[i] for i in p.a.source},p.a.archive)
            image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),W)
            print('image',j,fingerprint(image),len(image),sum(map(len,image.values())))
            print('reparse',p.screen.verify(image,model,Work()),check(p.projections,PATH,image))
            print('diff',[p.chunks[i][:5] for i in bits(m^z)])
    print('digest',digest([[str(t),a,b,y,n] for t,a,b,y,n in S]))
if __name__=='__main__':run()
