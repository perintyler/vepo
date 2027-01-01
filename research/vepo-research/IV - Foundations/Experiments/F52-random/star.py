from itertools import permutations
from fractions import Fraction as F
from math import factorial
if not __debug__:raise RuntimeError
charge=114409
for m in range(3,8):
    for k in range(2,m):
        s=m-k+1
        total=0
        for order in permutations(range(m)):
            charge+=1
            if charge>190000:raise RuntimeError
            paid=set()
            front=0
            due=[]
            while len(paid)<k:
                total+=1
                paid.update(due)
                if front>=k:continue
                j=min(range(front,m),key=lambda j:order[j])
                j=min(j,k-1)
                paid.add(j)
                due=list(range(front,j))
                front=j+1
        ans=F(total,factorial(m))
        assert ans==1+sum(F(1,j) for j in range(s+1,m+1))+F(s,s+1)
        print(m,k,ans)
print(charge)
