from cut641 import *
from math import log2
for (p,mode),H in completed(str(Path(__file__).parent/'topo.log')).items():
    N=sum(H.values())
    M=N-H[0,1,0]
    B=sum(n for (d,t,r),n in H.items() if r)
    assert all(0<=r<=1 for d,t,r in H)
    print("rate",p,log2(N),M/N,B/M,B/N,len(H))
    if p[0]==16:
        assert all(H[d+k,t<<k,r]*3**k==H[d,t,r]*comb(3,k) for d,t,r in [(0,1,0),(1,1,1),(2,1,0)] for k in range(4))
        print('counts',N,M,B)
