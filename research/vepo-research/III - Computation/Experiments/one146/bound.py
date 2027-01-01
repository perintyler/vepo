from math import log2,ceil
import sys
print(sys.version)
for a in (1/4,1/2,3/4):
    for n in (64,128,256,512,768,1024):
        p=2**n
        s=2**int(n*a)
        S=s+2
        L=n-int(n*a)
        b=int(L-2*log2(L)-4)
        g=(S+b-2)//(b-1)
        m=b*g*(2**b-1)
        assert S<=m<=p and m+2*n+6<=p-s and p//2+2*n+6<=p-s
        d=s//(4*L)
        q=ceil(log2(p*g))
        assert p<2**S if S<1000000 else n<S
        # Conservative cost of prefix, clipped exit, suffix retry and rare fallback
        F=(p//2+1)*(2*n+g)+(m+1)*S+2*p
        C=S+(p//2+1)*(q+1)+p+1+(p*F+2**q-1)//2**q
        A=S+(p//2+1)*(n+3)+p+1
        print(a,n,b,q,'hardRatio',C/(p*n)*(2/(1+a)),'meanRatio',A/(p*n)*2,'upper over refined per path',C/p-(n+log2(s)-log2(L))/2)

