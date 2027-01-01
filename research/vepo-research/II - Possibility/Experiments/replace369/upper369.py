from prune367 import *
from splice_proof import discover
def plan(i):
    return [(i,)]+remove(small,{1426,1427})
def check():
    V,C,rep,R,L=data()
    w=Work()
    for i in range(1534,1549):
        P=plan(i)
        try:B,Q=reduce_plan(L,R,P)
        except ValueError:
            print(i,'invalid');continue
        wk=Work()
        try:F=discover(B,Q,wk,width=2,hints=HINTS)
        except (OverflowError,ValueError):
            w.charge("total",wk["read"])
            print(i,"failed",wk)
            continue
        w.charge("total",wk["read"])
        H=[x for t in P for x in t]
        M=exclude(R,H,w)
        print('success',i,len(F),len(B),len(Q),wk)
        print('plan',P,len(M),max(m.bit_count()for m in M),w)
        return P
if __name__=='__main__':check()
