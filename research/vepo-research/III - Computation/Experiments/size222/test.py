from fractions import Fraction as Q
import sys
print(sys.version)
def calc(c,s,g,r):
    A=quarter+c*c/12
    B=quarter+s*s/12
    P=quarter+g*g/12-c*(2-3*g*g+g**3)/24
    R=quarter+g*g/12-c*(1-g*g)/12
    L=max(A,P,R)
    M=L+r*max(0,B-L)
    p=min(g,(1+c*c)/2)
    q=min(g,(1+s*s)/2)
    E=quarter+(g-c)*g**3/12
    H=third-p/9
    J=H-(1-p)*(1-g**4)/12
    K=max(E,third-q/9)
    U=max(H,E)-r*(max(H,E)-max(E,J))
    return max(M,K,U),[M,K,U],[A,B,P,R,H,E,J]
quarter,third=.25,1/3
best=(1,)
ops=0
for i in range(270,448,2):
    for j in range(448,571,2):
        s=j/1000
        g=(1+s*s)/2
        for k in range(1,50):
            ops+=1
            c=i/1000
            r=k/100
            best=min(best,(calc(c,s,g,r)[0],i,j,k))
print(best)
_,a,b,z=best
out=(1,)
for i in range(a*10-35,a*10+36):
    for j in range(b*10-35,b*10+36):
        s=j/10000
        g=(1+s*s)/2
        for k in range(max(1,100*z-90),min(4999,100*z+90)+1,3):
            ops+=1
            c=i/10000
            r=k/10000
            out=min(out,(calc(c,s,g,r)[0],i,j,k))
print(out,ops)
_,i,j,k=out
c,s,r=[Q(v,10000) for v in [i,j,k]]
g=(1+s*s)/2
quarter,third=Q(1,4),Q(1,3)
u,y,w=calc(c,s,g,r)
print(c,s,g,r,u,list(map(float,y)),list(map(float,w)))
