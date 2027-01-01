from linear223 import *
for C in [[1,2],[1,2,3],[3]]:
    p=Diagram(2)
    L=[0,0]
    for m in range(4):
        i=int(m not in C)
        L[i]=p.apply(L[i],p.cube(3,m))
    # OR of singleton assignments
    L=[0,0]
    for m in range(4):
        i=int(m not in C)
        L[i]=p.apply(L[i],p.cube(3,m),True)
    w=Work()
    result,data=solve(p,L,3,[(1 if m in C else -1,m)for m in range(4)],w)
    print(result,data)
    assert (result=='no')==(len(C)==2)
    for t in L:
        for W in [[-1,-2,4],[0,0,0]]:
            roots=C if t==L[0] else set(range(4))-set(C)
            assert oracle(p,t,closure(p,t),1,W,w)[0]==min(W[0]+sum(W[b.bit_length()]for b in bits(m))for m in roots)
