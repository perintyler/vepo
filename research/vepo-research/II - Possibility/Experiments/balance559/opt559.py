from res559 import *
from median_format import check
from byte_median import PATH
from attached_inverse import lift,observe
def combine(groups,target,cap,w):
    # Reuse two rows. A subtotal above target minus all negative contributions cannot help.
    low=sum(min(d for d,v,y in G) for G in groups)
    assert low<=min(0,target)
    high=target-low
    length=high-low+1
    w.charge('cells',2*length,400000)
    a=[None]*length
    b=[None]*length
    a[-low]=(0,1,0)
    active=[-low]
    for G in groups:
        nxt=[]
        w.charge('transitions',len(G)*len(active))
        for i in active:
            v,n,x=a[i]
            a[i]=None
            for d,u,y in G:
                assert u>=0
                k=i+d
                if not 0<=k<length or v+u>cap:continue
                old=b[k]
                if old is None:nxt.append(k)
                if old is None or v+u<old[0]:b[k]=(v+u,n,x|y)
                elif v+u==old[0]:b[k]=(old[0],n+old[1],min(x|y,old[2]))
        active=nxt
        a,b=b,a
        w['peak']=max(w['peak'],len(active))
    return a[target-low]

def local(p,r,z,c,d,fixed,V,R,B,w):
    x=r.model(z,w)
    assert all(x[i]==b for i,b in fixed.items())
    y=x|{TRUE:True}
    for Q in B:
        w.charge('assignments',1<<len(Q),400000)
        S=[i for i,(_,_,u,g,b,v) in enumerate(p.chunks) if abs(u) in Q or abs(g) in Q]
        w.charge('incidence',len(Q)*len(p.chunks))
        rows=[cl for cl in R if abs(cl[0]) in Q]
        options=[]
        for vals in product((False,True),repeat=len(Q)):
            y.update(zip(Q,vals))
            if not all(satisfies(C,y) for C in rows):continue
            flips=[j for j in S if all(y[abs(t)]==(t>0) for t in p.chunks[j][2:4])!=(r.target[j]^bool(z>>j&1))]
            options.append((sum(d[i] for i in flips),sum(c[i] for i in flips),sum(1<<i for i in Q if x[i]!=y[i])))
        for i in Q:y[i]=x[i]
        assert (0,0,0) in options and all(u>=0 for h,u,k in options)
        yield options

def main():
    p,r,z,N,dual,c,d,cap,free,fixed,V,R,B=prep()
    w=Work()
    G=list(local(p,r,z,c,d,fixed,V,R,B,w))
    from math import prod
    print('models',prod(map(len,G)))
    value,n,flip=combine(G,820,cap,w)
    print('opt',value/N,n,(dual+value)/N,dict(w))
    print('exact',value,N,dual)
    x=r.model(z,Work())
    y={i:(v^bool(flip>>i&1)) for i,v in x.items()}
    assert all(satisfies(C,y) for C in p.clauses)
    mask=sum(1<<i for i,v in enumerate(labels(p.chunks,y)) if v!=r.target[i])
    assert sum(d[i] for i in bits(mask^z))==820
    assert sum(c[i] for i in bits(mask^z))==value
    assert r.model(mask,Work())==y
    U=sum(b*(p.a.total-v if present else v) for (*_,b,v),present in zip(p.chunks,labels(p.chunks,y)))
    assert U*r.lines[81][0].denominator==dual+value
    full=lift(p.a.atlas,{i:y[i] for i in p.a.source},p.a.archive)
    image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
    rank=p.a.rank(image)
    assert p.a.select(rank)==(image,full)
    print('changed',list(bits(flip)))
    print('image',len(image),sum(map(len,image.values())),fingerprint(image),rank)
    print('check',p.screen.verify(image,y,Work()),check(p.projections,PATH,image))
if __name__=='__main__':main()
