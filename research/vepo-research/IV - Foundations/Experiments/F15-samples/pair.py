from math import comb
from fractions import Fraction as Q
if not __debug__: raise RuntimeError
def evaluate(d):
    den=d**3*(4*d-1)
    def h(j):
        if j==1: return den-2*d**3
        if j==2: return den
        return (d**3-3*j*j*d+2*j**3)*(4*d-1)
    row=[comb(d,i) for i in range(d+1)]
    altered=[(-1)**i*h(i)*c for i,c in enumerate(row)]
    affine=[(-1)**i*(d-i)*c for i,c in enumerate(row)]
    bad=[]
    for t in range(1,2*d+1):
        idx=range(max(0,t-d),min(t,d)+1)
        total=comb(2*d,t)
        assert abs(sum(affine[j]*row[t-j] for j in idx))*2<=total
        loss=abs(sum(altered[j]*row[t-j] for j in idx))
        if loss>d**3*total:
            bad.append((t,round(loss/(den*total),6)))
    return bad
for d in range(2,513):
    bad=evaluate(d)
    if bad: print("failed",d,len(bad),bad[:2])
print("completed 2..512")
