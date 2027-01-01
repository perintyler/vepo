from proj542 import *
N,M,D,F=frequencies()
_,_,L=load()
C=[(-2006,2005)]+constraints(L[1])
E=reduce_cost(N,M,D,F)
A=reduce_cost(N,M,D,F,True,True)
ref,_,_=projected(C,E,Work())
for typ in ['product','canonical']:
    if typ=='product':
        _,n,x=projected(C,A,Work())
        assert n==1
        pins=[(i if x[i] else -i,) for i in M if A[1][i]]
        for i,(r,g) in A[3].items():
            if bit(x,r) and bit(x,g):pins.extend([(r,),(g,)])
            else:pins.append((-r,-g))
    else:
        v,n,x=search(N,M,C,Work())
        lb,Q=certificate(N,M,C,set())
        assert lb==v and all(len(c)==1 for c in Q)
        pins=[(i if x[i] else -i,) for i,m in M.items() if m*2!=N]
    w=Work()
    v,n,y=projected(C+pins,E,w)
    assert objective(F,N,y)==v
    print(typ,len(pins),n,v/N,(v-ref)/N,dict(w))
