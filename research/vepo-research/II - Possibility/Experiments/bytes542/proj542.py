from fixed542 import *
from attached_rules import project

def projected(C,E,w):
    const,U,rows,extra=E
    hidden={i for i,v in U.items() if not v}
    core,archive=project(hidden,rows+C,w)
    W={i:v for i,v in U.items() if v}
    H=max(map(abs,W.values()))
    loss,count,x=search(2*H,{i:H-v for i,v in W.items()},core,w)
    if not count:return None,0,None
    for i,positive in reversed(archive):
        x[i]=False
        x[i]=any(not satisfies(c,x) for c in positive)
    assert all(satisfies(c,x) for c in rows+C)
    x={i:v for i,v in x.items() if i not in extra}
    value=const+sum(min(0,v) for v in U.values())+loss//2
    assert value==reduced_score(E,x)
    return value,count,x

def trial():
    N,M,D,F=frequencies()
    _,_,L=load()
    E=reduce_cost(N,M,D,F)
    for cut in [[],[(-2006,2005)]]:
        w=Work()
        try:
            v,n,x=projected(cut+constraints(L[1]),E,w)
            print('leaf',cut,v/N,n,dict(w))
            assert objective(F,N,x)==v
        except OverflowError as e:print('cap',cut,e,dict(w))
if __name__=='__main__':trial()
