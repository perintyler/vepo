from base345 import *
for n in [3,10,30,100]:
    V=set(range(1,n+2));L={v:{v}for v in V}
    C=[(-i,-1,(i-1)%n+2)for i in range(2,n+2)]
    D,R=project(set(),V,C,Work())
    G=witness(D,R)
    assert sizes(G,L,Work())[0]==(n,n)
    for i in range(2,n+2):
        X={i,1}
        assert [row for row in C if not any((abs(x)in X)==(x>0)for x in row)]==[C[i-2]]
    T=library(V,L,[])
    try:P=splice(D,R,L,T,mask_table(V,T),Work())
    except ValueError as e:
        assert str(e)=="incomplete menu" and n>8
        print("uncertified stuck",n)
    T=T[1:]+T[:1]
    P=splice(D,R,L,T,mask_table(V,T),Work())
    verifyroute(D,R,P,L)
    verifyroute(D,R,[{v}for v in sorted(V-{1})]+[{1}],L)
    print('cycle',n,'first',n,'opt',1,'splice peak',max(map(len,P)))
