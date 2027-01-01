from curves428 import *
from spelling_cost import convolve
def endpoints(ts,L):
    return [[(h[0][0],h[-1][1]) for h in per_length(t,L)] for t in ts.values()]
def product_min(parts,L):
    z=[0]
    for row in parts:z=convolve(z,row,L)
    return z
def scan(parts,L):
    result=[]
    for j in range(17):
        result.append(product_min([[a*(16-j)+b*j for a,b in row] for row in parts],L))
    assert all(not c%16 for r in [result[0],result[-1]] for c in r)
    a,b=[[c//16 for c in r] for r in [result[0],result[-1]]]
    peaks=[]
    for j,r in enumerate(result):
        regrets=[c-(16-j)*x-j*y for x,y,c in zip(a,b,r,strict=True)]
        assert min(regrets)==0
        peaks.append(max((Fraction(q,16),k,j) for k,q in enumerate(regrets)))
    print("peaks",peaks)
    print("best",max(peaks))
    return a,b
if __name__=="__main__":
    ts,order,L=load()
    parts=endpoints(ts,L)
    a,b=scan(parts,L)
    print("work",dict(L))
