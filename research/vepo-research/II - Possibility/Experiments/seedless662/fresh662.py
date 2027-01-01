from nav661 import *
from repair636 import inspect_cases
from hashlib import sha256
def trials():
    control=Path(__file__).parent.parent/'seams636/scan.log'
    assert sha256(control.read_bytes()).hexdigest()=='78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca'
    guards=inspect_cases()
    for p,V,F,T,D,_ in formulas():
        assert set(F).isdisjoint(T) and len(set(T))==len(T)
        yield p,set(V),set(F)|set(guards[p]),set(T),D
def compile0(p,V,B,T,D):
    print("size",p,len(V),len(B),len(T),len(D))
    full=Projection(V,sorted(B|T),D)
    weak=Projection(V,sorted(B),D)
    print("ends",p,dict(full.work),dict(weak.work))
    w=Work()
    target,H=subsets(full,weak,D,w)
    print("filter",p,dict(w))
    reference=None
    for mode in ('direct','filter'):
        u=Work()
        M,R=(full,D) if mode=='direct' else (target,H)
        try:
            g,E=joint(V,B,R,sorted(T),u)
            tests=requirements(M,g,E,u)
            C=set(cuts(tests,u))
            if not all(C):raise ValueError('impossible')
        except (AssertionError,OverflowError,ValueError) as exc:
            print('unknown',p,mode,repr(exc),dict(u))
            continue
        print("ok",p,mode,len(tests),len(C),len(set().union(*C)),dict(u))
        if reference is not None:assert C==reference
        else:reference=C
    if reference is not None:print('result',json.dumps([p,sorted([sorted(r) for r in reference])]))
if __name__=='__main__':
    for args in trials():compile0(*args)
