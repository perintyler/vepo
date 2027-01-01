from corridor330 import *
def project(X,Y,C,w):
    D=X^Y
    R=[]
    for row in C:
        w.charge('read',len(row))
        if any(abs(i)not in D and (abs(i)in X)==(i>0)for i in row):continue
        A=[abs(i)for i in row if abs(i)in D and (abs(i)in X)==(i>0)]
        B=[abs(i)for i in row if abs(i)in D and (abs(i)in Y)==(i>0)]
        assert A and B
        R.append((A,B))
    return D,R
def bounds(X,Y,C,L,w):
    D,R=project(X,Y,C,w)
    lower={i:set()for i in D}
    upper={i:set()for i in D}
    for A,B in R:
        if len(A)==len(B)==1:lower[A[0]].add(B[0])
        upper[A[0]].add(B[0])
    def peak(G):
        return max((files(row,L)for row in components(G,w)),default=0)
    return peak(lower),peak(upper),files(D,L)
