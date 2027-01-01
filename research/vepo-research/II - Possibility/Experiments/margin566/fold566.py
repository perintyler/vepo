from dp565 import *
from bisect import bisect_right
INF=10**18

def trim5(A,P):
    best=None
    B=[]
    for h in sorted(A):
        c,n,y,g=A[h]
        u=c-P*h
        if best is None or u<best:
            best=u
            B.append((h,c,n,y,g))
        elif u==best and h-B[-1][0]<B[-1][-1]:
            B[-1]=(*B[-1][:4],h-B[-1][0])
    return B

def merge5(T,P,cap,w,end,mode):
    T=[trim5({h:(c,n,y,INF) for h,c,n,y in L},P) for L in T]
    lone=[L[0][-1] for L in T if len(L)==1 and L[0][:4]==(0,0,1,0)]
    T=[L for L in T if len(L)>1 or L[0][:4]!=(0,0,1,0)]
    def width(L):return L[-1][0]-L[0][0]
    if mode=='big':T.sort(key=lambda L:(-len(L),width(L)))
    elif mode=='price':
        T.sort(key=lambda L:(len(L)<=2,Fraction(width(L),len(L)-1) if len(L)>1 else 0))
    rest=sum(L[0][0] for L in T)
    B=[(0,0,1,0,min(lone,default=INF))]
    for L in T:
        rest-=L[0][0]
        w.charge('pairs',len(B)*len(L))
        A={}
        for h,c,n,y,g in B:
            for d,u,k,z,f in L:
                if h+d+rest>end:break
                if c+u>cap:continue
                q=A.get(h+d)
                if q is None:
                    if 2*len(A)+len(B)>=365000:raise OverflowError('live')
                    A[h+d]=(c+u,n*k,y|z,min(f,g))
                elif c+u<q[0]:A[h+d]=(c+u,n*k,y|z,min(f,g))
                elif c+u==q[0]:A[h+d]=(q[0],q[1]+n*k,min(y|z,q[2]),min(q[3],f,g))
        w.charge('visited',len(A))
        B=trim5(A,P)
        w['peak']=max(w['peak'],len(A)+len(B))
    return B

def main(mode):
    T,P,cap,N=data()
    w=Work()
    try:L=merge5(T,P,cap,w,66597,mode)
    finally:print('work',mode,dict(w))
    i=0
    U=[]
    K=[]
    gaps=[]
    for B in range(66598):
        while i+1<len(L) and L[i+1][0]<=B:i+=1
        h,c,n,y,g=L[i]
        assert h<=B and c+P*(B-h)<=cap
        U.append(sha256(str(c-P*h).encode()).hexdigest())
        K.append(n)
        gaps.append(g-(B-h))
    print('results',len(L),sum(v<=0 for v in gaps),min(gaps),sum(v<INF//2 for v in gaps))
    print('digests',digest(U),digest(K))
    assert digest(U)=='cf695606ee00249ee0d361704b71fcb7cfb09e64ccb830f11fb3e1e02a12ae13'
    assert min(gaps)>0 and digest(K)=='c1f12b46b0051c79bb1026cf35f2d8717d3b5c9d8baab1fc1a5528b90c872f4c'
if __name__=='__main__':main('big')
