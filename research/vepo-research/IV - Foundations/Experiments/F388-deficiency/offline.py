from itertools import combinations,product
from fractions import Fraction as F
units=0
actions=list(product(range(3),repeat=2))
def value(P,w,A):
    return sum(max(sum(a*b*c for a,b,c in zip(v,w,x)) for v in A) for x in zip(*P))
for k in (1,2,4,8,16,32):
    a=F(k+1,k)
    Z=a+1+1/a
    t=a-1
    A=[[F(1,3)]*3,[a/Z,1/Z,1/(a*Z)],[1/Z,a/Z,1/(a*Z)]]
    B=[A[0],[1/(a*Z),1/Z,a/Z],[1/Z,1/(a*Z),a/Z]]
    assert all(sum(x)==1 for x in A+B)
    v=lambda P:sum(map(max,zip(*P)))/3
    assert v(A)-v(B)==(a/Z-F(1,3))/3
    best=0
    for i in range(7):
        w=[F(i,12),F(6-i,12)] # action entries are twice payoff
        for s in (1,2,3):
            for menu in combinations(actions,s):
                assert units+2<=750000
                units+=2
                best=max(best,abs(value(A[1:],w,menu)-value(B[1:],w,menu)))
    assert best==t*t/(2*a*Z)
    print(k,best,v(A)-v(B))
print('units with replay',2*units)
