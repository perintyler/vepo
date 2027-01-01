from fractions import Fraction
from collections import Counter
Z=((0,0),)
def line(a,b):return ((a,b),)
def hull(values):
    out=[]
    for x,y in sorted(values):
        if out and (out[-1][0]==x or out[-1][1]<=y):
            continue
        while len(out)>1:
            a,b=out[-2]
            c,d=out[-1]
            if (b-d)*(x-c)>(d-y)*(c-a):break
            out.pop()
        out.append((x,y))
    assert out and len(out)<=4096
    return tuple(out)

def plus(A,B):
    if A==Z:return B
    if B==Z:return A
    i=j=0
    out=[]
    while True:
        a,b=A[i]
        c,d=B[j]
        out.append((a+c,b+d))
        if i+1==len(A):
            if j+1==len(B):break
            j+=1
        elif j+1==len(B):
            i+=1
        else:
            v,w=A[i+1]
            x,y=B[j+1]
            t=(v-a)*(d-y)-(x-c)*(b-w)
            i+=t<=0
            j+=t>=0
    assert len(out)<=4096
    return tuple(out)

def knots(H):
    for (a,b),(c,d) in zip(H,H[1:]):
        yield Fraction(c-a,c-a+b-d)
def evaluate(H,u,v):
    return min(x*u+y*v for x,y in H)
