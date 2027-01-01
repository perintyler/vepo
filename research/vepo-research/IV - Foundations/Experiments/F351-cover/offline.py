from fractions import Fraction as Q
from itertools import combinations
used=0
def charge(q):
    global used
    assert used+q<=850000
    used+=q
def verify(n,r,rows,omit,nu):
    charge(n*len(rows))
    mass=sum(w for S,w in rows)
    assert all(len(S)-int(omit(S) in S)!=r for S,w in rows)
    errors=[sum(w for S,w in rows if len(S)-int(i in S)==r) for i in range(n)]
    assert Q(min(errors),mass)==1-1/nu

assert sum(n*n*(1+max(0,(n-1)//2-2)) for n in range(5,35))<700000
for n in range(5,35):
    pairs=[({i,i+1},1) for i in range(0,n-1,2)]
    nu=Q(n//2)
    if n==5:
        pairs=[({0,1},1),({1,2},1),({3,4},2),({1,3,4},1)]
        nu=Q(5,2)
    if n==7:
        pairs=[({i,i+1},w) for i,w in enumerate([3,1,2,2,1,3])]+[({1,3,5},1)]
        nu=Q(13,4)
    verify(n,2,pairs,lambda S:min(S)+1,nu)
    for r in range(3,(n-1)//2+1):
        rows=[({(i+j)%n for j in range(r)},1) for i in range(n)]
        def omit(S):
            bit=0 in S
            order=list(range(n-r+1,n))+list(range(1,r)) if bit else list(range(1,n))
            for j,i in enumerate(order):
                if i in S:
                    return order[j+1]
            raise AssertionError
        verify(n,r,rows,omit,Q(n,r))
    if n%5==0 or n in (7,34): print(n,nu,used)
print("units",used)

