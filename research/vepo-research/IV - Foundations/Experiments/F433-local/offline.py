from functools import cache
from fractions import Fraction
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def solve(b,full):
    total=(1<<b)-1
    @cache
    def dp(left,cells):
        charge(1)
        if left<=cells: return 0,(1,)*left
        if cells==1: return ((1<<left)-1)*(left-1).bit_length(),(left,)
        best=None
        sizes=range(1,left+1) if full else [min(left,1<<i) for i in range((left-1).bit_length()+1)]
        for a in sizes:
            charge(1)
            rest,path=dp(left-a,cells-1)
            mass=(1<<left)-(1<<(left-a))
            cand=(mass*(a-1).bit_length()+rest,(a,)+path)
            if best is None or cand<best: best=cand
        return best
    opt=None
    single=None
    for q in range((b-1).bit_length()+1):
        if q>=2 and q*total>=opt[0]: break
        cost,parts=dp(b,1<<q)
        cand=(q*total+cost,q,parts)
        if q==1: single=Fraction(cand[0],total)
        if opt is None or cand<opt: opt=cand
    cost,q,parts=opt
    assert sum(parts)==b and len(parts)<=1<<q
    charge(b)
    assert len({(i,j) for i,size in enumerate(parts) for j in range(size)})==b
    return Fraction(cost,total),q,parts,single

for b in range(2,41):
    assert solve(b,True)[0]==solve(b,False)[0]
for b in (4,8,16,32,64,128,256,512,1024):
    cost,q,parts,single=solve(b,False)
    print(b,(b-1).bit_length(),round(float(single),6),round(float(cost),6),q,parts)
print('charged incl replay',2*units)
