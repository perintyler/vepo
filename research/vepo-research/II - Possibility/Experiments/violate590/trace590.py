from vio590 import *
def trace(cases,base):
    p,R,C,J,H,ix,_=base
    A,rows,G=theory(p,C,ix)
    T,W,b=price(p)
    w=Work()
    Q=[P for D,P in cores() if not D]
    for D in cases:
        need=[c for j in D for c in soft(*p.chunks[j][2:4],True)]
        units,_=simplify_units(rows+need,w)
        paid={i-pay for i in units if pay<=i<TRUE}
        V=[r for r in Q if not paid.intersection(r)]
        v,k,Y=hit(V,W,w)
        lost=set(Y)|paid
        e=b+sum(W[i] for i in lost)
        print('bound',D,sorted(paid),k,(e-ix.loss)/p.a.total)
        K=C+[t for t in need if TRUE not in t]
        if simplify_units(K+[c for j,t in enumerate(T) if j not in lost for c in t],w):
            f,I=extensions(set(ix.reference),K,T,lost,w)
            if I[0]:
                x=f|address(I,0,w)
                assert all(satisfies(c,x) for c in K) and cost(p,x)==e
                print('exact',I[0],len([j for j in x if x[j]!=ix.reference[j]]))
        reason={TRUE:None}
        for i in range(100):
            n=len(reason)
            for j,c in enumerate(need+rows):
                w.charge('causes',len(c))
                if any(t in reason for t in c):continue
                open_=[t for t in c if -t not in reason]
                assert open_
                if len(open_)==1:reason[open_[0]]=(j-len(need),c)
            if len(reason)==n:break
        if len(D)==2:
            seen=set()
            def visit(t):
                if t in seen or t==TRUE:return
                seen.add(t)
                j,c=reason[t]
                for h in c:
                    if h!=t:visit(-h)
                print('row',j,t,c)
            for i in sorted(paid):visit(i+pay)
    print(dict(w))
if __name__=='__main__':trace([[1431],[1601],[1431,1601]],cached())
