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
quarter,third=Q(1,4),Q(1,3)
c,s,r=Q(1999,5000),Q(4809,10000),Q(27,100)
g=(1+s*s)/2
u,Y,W=calc(c,s,g,r)
assert 0<c<s<g<1 and 0<r<Q(1,2) and u<Q(26493,100000)
print(c,s,g,r,u,Y,W)
# x>g. W reaches before x or the direct hidden-owner test uses earlier witnesses.
# Distinct W priority, e may coincide with W or another witness.
import itertools
n=20
ops=0
for oth in range(3):
    for same in [0,1]:
        for k in [13,16,19]:
            count=hit=0
            for a in itertools.product(range(n),repeat=2+oth):
                ops+=1
                w,d,*others=[(i+.5) for i in a]
                if d>=k or (same and w>=k):continue
                count+=1
                if w<k:
                    hit+=1
                    continue
                S=[j for j in others if j<k]
                if d<=float(c)*k or (len(S)>=2 and d<=float(g)*k) or all(d<=j for j in S):hit+=1
            p=(1+float(c)**2)/2
            assert hit/count>=p+(1-p)*k/n-2/n
            print(oth,same,k,hit,count)
assert ops<3000000
print(ops)
