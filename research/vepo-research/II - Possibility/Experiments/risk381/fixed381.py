from adapt380 import expected
from context366 import data,Work,Counter
from cuts340 import regions
from refine350 import refine,files,obstruction,propagate
from detour import HINTS,valid
from itertools import product
def patterns(L,R,w,hints=()):
    n=max(L)
    def visit(U,T):
        P,H=refine(L,R,w,2,U,T)
        if files(P,L)<=2:return
        parts=regions(P,R,w)
        if len(parts)!=1 or parts[0]!=P:
            for child in parts:
                if files(child,L)>2:yield from visit(child,H)
            return
        groups={frozenset(t&P)for t in H if len(t&P)>1}
        assert all(files(t,L)<=2 for t in groups)
        rows=obstruction(n,R,P,sorted(groups,key=sorted),w)
        facts,bad=propagate(n,rows,P,w)
        for v in sorted(P):
            if bad>>v&1:continue
            D=frozenset(i for i in P if facts[2*n+i]>>v&1)
            F=frozenset(x for i in L for x in [i,-i] if facts[x]>>v&1)
            assert v in D
            yield D,F
    return list(visit(set(L),set(map(frozenset,hints))))
def minimal(sets):
    A=set(sets)
    return sorted([s for s in A if not any(t<s for t in A)],key=lambda s:(len(s),sorted(s)))
def run():
    V,C,rep,R,L=data()
    w=Work()
    M=patterns(L,R,w,HINTS)
    A=minimal([D for D,F in M])
    print("residual",len(M),len(A),w)
    P=[900,952,1020,1616]
    for D in A:print("set",sorted(D),sorted(set(P)&D))
    old,new=expected()
    Z=minimal([D&set(P)for D in A])
    codes=[sum(1<<j for j,i in enumerate(P)if i in D)for D in Z]
    for B in [old,new,Counter(old)+Counter(new)]:
        N=sum(B.values())
        s=sum(a*b for i,a in B.items()for j,b in B.items()if any((i^j)&k==k for k in codes))
        print("upper",codes,s/N**2)
    print('forced',[(len(D),len(F))for D,F in M][:60])
if __name__=='__main__':run()
