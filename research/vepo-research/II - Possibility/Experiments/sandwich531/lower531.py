from static528 import *
from split529 import inputs
def source():
    S,R=inputs(True)
    w=Work()
    H={abs(i) for c in R for i in c}-S
    F,stack=forget2(H,R,w)
    O,H,D,A,M=encode(*data())
    gates=[r for r in D if any(abs(i) in O-S for i in r) and all(abs(i) in O for i in r)]
    # Recover reach definitions from encoding alone, with no original clauses.
    V,_,roots,occ,arcs=data()
    U,_,E,B,N=encode(V,[],roots,occ,arcs)
    assert (U,B,N)==(O,A,M)
    gates=[r for r in E if all(abs(i) in O for i in r)]
    # Filter y -> reachable constraints from the conjunction defining observation.
    gates=set(gates)-{tuple(sorted((-i,A[i]))) for i in M}
    assert len(gates)>0
    return S,F,O,sorted(gates),A
def lower():
    S,F,O,G,A=source()
    F+=G+[(i,) for i in sorted(set(A.values())-{T})]
    return O,sorted(F)
def run(O,F):
    w=Work()
    total=0
    try:
        for path,S,r,order,width in partition(O,F,w):
            z=compile_index(S,r,order,w)[0]
            print(path,len(S),width,z.bit_length())
            total+=z
    finally:print(dict(w))
    print(total,total.bit_length())
if __name__=='__main__':run(*lower())
