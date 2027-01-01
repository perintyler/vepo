from common686 import *
def pair(a,A,B):
    # A on original variables, B on a fresh copy constrained to the same image.
    def f(i):return i if abs(i)==TRUE else i+3000*(1 if i>0 else -1)
    assert min(abs(f(i)) for i in a.x)>max(a.x)
    C=set(A)|{tuple(map(f,r)) for r in B}
    for q in a.obs.values():
        t=tuple(map(f,q))
        C.update(tuple(-i for i in q)+(j,) for j in t)
        C.update(tuple(-i for i in t)+(j,) for j in q)
    return C
if __name__=='__main__':
    a,S,out=active()
    qs=[z[0][1] for _,z in sorted(out.items())]
    H=set().union(*qs)
    for i,j in [(1,0),(0,1)]:
        C=pair(a,qs[i],qs[j])
        assert not implies(a,C,C|H,Work())
