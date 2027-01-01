from fresh662 import trials
from law_index import LawIndex
from caller_projection import OFFSET
from attached_rules import TRUE
import json

def encode(V,B,D):
    v=max(V,default=0)+1
    names={}
    M={}
    A=set(B)
    for j,row in sorted(D.items()):
        key=tuple(sorted(set(row)-{TRUE}))
        t=names.setdefault(key,v+len(names))
        A.update((-t,l) for l in key)
        A.add((t,*(-l for l in key)))
        M[2*j]=(t,)
        M[2*j+1]=(-t,)
    assert v+len(names)<OFFSET
    return V|set(names.values()),A,M

def direct(p,V,B,T,D):
    U,F,M=encode(V,B,D)
    print('encoded',p,len(U),len(F),len(M))
    try:a=LawIndex(U,F,T,M)
    except (ValueError,OverflowError) as e:
        print('unknown',p,repr(e))
        return
    k=a.optimum([1]*len(T))
    print('solved',p,len(a.cuts),len(T)-len(a.free),k.cost,k.count,a.count>>len(a.free),dict(a.projection.work),dict(a.projection.resolution))
    print('result',json.dumps([p,sorted(sorted(a.options[i] for i in c) for c in a.cuts)]))
if __name__=='__main__':
    for args in trials():direct(*args)
