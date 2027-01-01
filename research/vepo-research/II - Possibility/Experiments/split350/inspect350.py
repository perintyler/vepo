from cuts340 import regions
from verify349 import *
from refine350 import refine,files
def locate(R,L,k):
    w=Work()
    def visit(U,T):
        P,hints=refine(L,R,w,k,U,T)
        if files(P,L)<=k:return
        parts=regions(P,R,w)
        print('partition',k,len(P),files(P,L),[(len(p),files(p,L))for p in parts],flush=True)
        if len(parts)==1 and parts[0]==P:
            yield P,{t&P for t in hints if len(t&P)>1}
            return
        for child in parts:
            if files(child,L)>k:
                yield from visit(child,hints)
    leftover=list(visit(set(L),set()))
    print("residual",k,len(leftover),w,flush=True)
    return leftover
if __name__=='__main__':
    a,b,V,C,rep,R,L=next(row for row in records()if row[0]==16)
    for k in [4,3,2]:
        for P,F in locate(R,L,k):
            print('survivors',k,len(P),files(P,L),len(F),sorted(P)[:50],flush=True)
