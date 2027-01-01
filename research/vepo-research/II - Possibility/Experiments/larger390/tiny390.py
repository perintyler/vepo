from larger390 import *
from detour import valid
def verify():
    R=[(-1,2,4,5),(-2,3,4,5),(-3,1,4,5)]
    X,G,Y=[units(R,s,Work())for s in [{-1,-2,-3},{1,-2,-3},{1,2,3}]]
    assert not G-X-Y and isinstance(attempt(R,X,G,Y,Work()),tuple)
    for j in range(1,7):
        U={i+1 for i in range(3)if j>>i&1}
        assert not valid(U,R) and valid(U|{4},R)and valid(U|{5},R)
    print('Sol gap',0,1)
    V,C,rep,R,L=data()
    B=targets();b=B[5]
    U=set().union(*B)
    assert not {122,125}&U and all(Counter(rep.values())[i]==1 for i in [122,125])
    w=Work()
    alive={m:F for m in product(*[(-i,i)for i in sorted(b)]) if(F:=units(R,m,w))}
    X=alive[tuple(-i for i in sorted(b))];Y=alive[tuple(sorted(b))]
    for z in alive.values():
        if z in [X,Y]:continue
        assert z-X-Y=={122,-125} and isinstance(attempt(R,X,z,Y,w),list)
    print("support5",len(alive),w)
verify()
