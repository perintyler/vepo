from gen565 import *
from hashlib import sha256
from pathlib import Path
def data():
    path=Path(__file__).with_name('tables.log')
    assert sha256(path.read_bytes()).hexdigest()=='786d16a76818d56d3482ba4831ddb166a0f4cec8aeb6456c8cfb96cdeb4e2fdb'
    return json.loads(path.read_text().splitlines()[-1][5:])
def join(T,P,cap,w,end=66597,order='big',ties=True):
    if not ties:T=[trim({h:(v,n,y) for h,v,n,y in L},P,cap,False) for L in T]
    T=[L for L in T if len(L)>1 or tuple(L[0])!=(0,0,1,0)]
    def width(L):return L[-1][0]-L[0][0]
    if order=='big':T.sort(key=lambda L:(-len(L),width(L)))
    elif order=='small':T.sort(key=lambda L:(width(L),len(L)))
    elif order=='ratio':T.sort(key=lambda L:width(L)/(len(L)-1) if len(L)>1 else 0)
    rest=sum(L[0][0] for L in T)
    B=[(0,0,1,0)]
    for j,L in enumerate(T):
        rest-=L[0][0]
        if j%50==0:print('at',j,len(B),len(L),w['pairs'])
        w.charge('pairs',len(B)*len(L))
        A={}
        for h,c,n,y in B:
            for d,u,k,z in L:
                if h+d+rest>end:break
                if c+u>cap:continue
                q=A.get(h+d)
                if q is None:
                    if 2*len(A)+len(B)>=370000:raise OverflowError('live')
                    A[h+d]=(c+u,n*k,y|z)
                elif c+u<q[0]:A[h+d]=(c+u,n*k,y|z)
                elif c+u==q[0]:A[h+d]=(q[0],q[1]+n*k,min(y|z,q[2]))
        w.charge('visited',len(A))
        B=trim(A,P,cap,ties)
        w['peak']=max(w['peak'],len(A)+len(B))
    return B
