from carry564 import *
def trim(A,P,cap,ties=True):
    best=None
    out=[]
    for h in sorted(A):
        c,n,y=A[h]
        if c>cap:continue
        q=c-P*h
        if best is None or q<best or ties and q==best:
            out.append((h,c,n,y))
            best=q
    return out
def generate():
    args=setup()
    prep=analyze(*args)
    p,r,z,N,dual,c,d,G,cap,P=args
    free,fixed,V,R,B=prep
    Q=max(B,key=len)
    small=local(p,r,z,c,d,fixed,V,R,[U for U in B if U!=Q],Work())
    w=Work()
    large=build_group(args,prep,set(Q),w)
    print('large',len(large),dict(w))
    def raw():
        yield large
        for L in small:
            A={}
            for h,u,y in L:add(A,h,u,1,y,w)
            yield A
    sizes=[]
    T=[]
    for A in raw():
        L=trim(A,P,cap)
        T.append(L)
        sizes.append((len(A),len(L),len(trim(A,P,cap,False))))
    print('first',sizes[0],T[0][0][0],T[0][-1][0])
    print('sizes',[sum(z) for z in zip(*sizes)],Counter(len(L) for L in T).most_common(18))
    print('span',sum(L[0][0] for L in T),sum(L[-1][0] for L in T))
    print('sum',len(T),sum(len(L) for L in T))
    print('json',json.dumps([T,P,cap,N]))
if __name__=='__main__':generate()
