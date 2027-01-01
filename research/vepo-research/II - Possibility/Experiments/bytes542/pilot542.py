from energy542 import *
def pilot():
    N,M,D,F=frequencies()
    _,_,L=load()
    for af in [True,False]:
        E=reduce_cost(N,M,D,F,af)
        const,U,rows,extra=E
        base=const+sum(min(v,0) for v in U.values())
        print('affine',af,'extras',len(extra),'base',base/N,'ties',sum(not v for v in U.values()))
        H=max(map(abs,U.values()))
        W={i:H-v for i,v in U.items()}
        bounds=[]
        for j,l in enumerate(L):
            v,c=certificate(2*H,W,rows+constraints(l),set())
            bounds.append(((base+v//2)/N,j,len(c)))
        print('bounds',sorted(bounds)[:4])
        for k,j,h in sorted(bounds)[:1]:
            w=Work()
            try:
                v,n,x=optimize(constraints(L[j]),E,w)
                print('best_leaf',j,v/N,n,dict(w))
                assert objective(F,N,x)==v
            except OverflowError as e:print('capped',j,e,dict(w))
if __name__=='__main__':pilot()
