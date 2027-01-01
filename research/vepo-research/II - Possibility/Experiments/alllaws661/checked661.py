from unpack660 import *
for p,V,F,T,D,G,prior in docs():
    w=Work()
    try:
        grp,edges=joint(V,F|G,D,sorted(T),w)
        print("joint",p,len(grp),len(edges))
        rules=conditions(Projection(V,sorted(F|G|T),D),grp,edges,w)
        print("full",p,len(rules))
    except (OverflowError,ValueError,AssertionError) as exc:print('unknown',p,repr(exc))
    print('work',p,dict(w))
