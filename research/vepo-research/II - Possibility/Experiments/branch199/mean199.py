from pop199 import *
def cross(rows,tab):
    for (E,F),(n,l,r) in rows.items():
        for (e,G),(m,a,b) in tab.items():
            W.charge('convolve',len(F)*len(G))
            out=Counter()
            for j,k in F:
                for u,v in G:out[j+u]+=k*v
            yield E+e,tuple(sorted(out.items())),n*m,l|a,r|b
def products(tables):
    rows={(0,((0,1),)):(1,0,0)}
    for i,(mask,tab,base) in enumerate(tables):
        if i==len(tables)-1:
            if len(rows)*len(tab)>250000:raise OverflowError
            yield from cross(rows,tab)
            return
        update={}
        for E,F,n,l,r in cross(rows,tab):
            m,a,b=update.get((E,F),(0,l,r))
            update[E,F]=n+m,min(a,l),max(b,r)
            if len(update)+len(rows)>250000:raise OverflowError
        rows=update
    yield 0,((0,1),),1,0,0

def median(p,h):
    iso,core,tables=pieces(p,h)
    tables.sort(key=lambda r:r[0].bit_count())
    N=B=0
    N=1
    for m,tab,base in tables:
        z=sum(n for n,a,b in tab.values())
        N,B=N*z,B*z+N*base
    upper=sum(m.bit_count() for m,_,_ in tables)
    thresholds=sorted({g-e for x,T,v in core for y,(_,a,b,e,g),n in T if y})
    C=[]
    for x,T,(mult,l,r) in core:
        fixed=0
        weights=Counter()
        corr=[0]*(1+upper)
        for y,(d,a,b,e,g),n in T:
            if not y:fixed+=n*d;continue
            fixed+=n*(B+N*g)
            weights[g-e]+=n
            for k in range(1+upper):
                corr[k]+=n*(min(a+k,b)-min(e+k,g))
        C.append((x,mult,l,r,fixed,corr,tuple(weights[t] for t in thresholds)))
    u=sum(p)^iso
    M=iso.bit_count()
    scale=1<<M
    size=(sum(n*(N if x else 1) for x,n,*_ in C))*scale
    best=old=new=None
    total=seen=ways=worst=0
    for E,F,m,a,b in products(tables):
        W.charge('profile',1)
        assert sum(n for k,n in F)==N
        W.charge('stop',len(F)*len(thresholds))
        gains=[sum((t-j)*v for j,v in F if j<t) for t in thresholds]
        W.charge('pairs',len(C)*len(thresholds))
        for x,n,l,r,fixed,corr,w in C:
            if not x and a:continue
            cost=fixed+corr[E]-sum(k*j for k,j in zip(w,gains))
            score=cost*scale+size*M//2
            count=n*m*scale
            if not l|a:old=score
            if r|b==u:new=score
            if best is None or score<best:best=score;ways=0;rep=l|a
            if best==score:ways+=count
            worst=max(score,worst)
            total+=score*count
            seen+=count
    assert old is not None and new is not None and seen==size
    return size,total,ways,rep,best,old,new,worst
if __name__=='__main__':
    from pathlib import Path
    import ast
    t,p,_=next(inputs())
    vals=median(p,1<<75)
    print(vals,W,flush=True)
    n,total,k,z,opt,old,new,worst=vals
    hist=ast.literal_eval((Path(__file__).parent.parent/'twins195'/'first.log').read_text().splitlines()[1][8:-1])
    assert n==hist[0] and total==sum(i*v for i,v in hist.items())
    print('means',[i/n for i in (opt,old,new,worst)])
