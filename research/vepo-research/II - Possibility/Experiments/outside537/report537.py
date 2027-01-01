from outside537 import *
from collections import Counter
from fractions import Fraction
from math import log2
def evaluate():
    mapping,sizes,L=data()
    N=sum(sizes)
    rows=Path(__file__).with_name('total.log').read_text().splitlines()
    val=next(r for r in rows if r.startswith('values '))
    z={int(i):k for i,k in json.loads(val[7:]).items()}
    assert len(z)==1701 and all(0<=x<=N for x in z.values())
    X={i:x*2>N for i,x in z.items()}
    Y={i:x*2>=N for i,x in z.items()}
    print('zero one tie',sum(x==0 for x in z.values()),sum(x==N for x in z.values()),sum(2*x==N for x in z.values()))
    for A in [X,Y]:
        j,=[k for k,(p,_,_,_) in enumerate(L) if all(A[abs(i)]==(i>0) for i in p)]
        _,fixed,C,o=L[j]
        bad=[r for r in C+[[i] for i in fixed] if not any(A[abs(i)]==(i>0) for i in r)]
        print('threshold',j,sum(A.values()),len(bad),Counter(map(len,bad)))
    entropy=lambda x:sum((n/N)*(log2(N)-log2(n)) for n in [x,N-x] if n)
    print('entropy',log2(N),sum(map(entropy,z.values())))
    print('distance',sum(min(n,N-n) for n in z.values())/N)
    print('ratios',[(i,z[i]/N) for i in [900,1326,1649,1654,1873,2109,2167]])
if __name__=='__main__':evaluate()
