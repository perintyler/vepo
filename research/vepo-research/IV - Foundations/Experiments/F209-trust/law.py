from math import comb
from pathlib import Path
def B(n):return comb(n,2)
def predicted(n,a,b):
    r=n-a-b
    return B(n)+n+B(r) if r>0 else B(n)+max(0,n+r-1)
for line in Path('second.txt').read_text().splitlines():
    if 'save' in line:
        n,a,b,_,cost=map(int,line.split()[:5])
        assert cost==predicted(n,a,b)
ops=0
for n in range(1,21):
    for x in range(n+1):
        for y in range(n+1):
            r=max(0,x+y-n)
            for h in range(r,min(x,y)+1):
                assert ops<50000
                ops+=1
                upper=x*y+B(n-h)-(x-h)*(y-h)+n-h
                assert upper==B(n)+n+h*(x+y-n)-B(h+1)
                assert upper<=B(n)+n+B(r)
                if h==r:assert upper==B(n)+n+B(r)
                if h:
                    exact=upper
                else:
                    u=max(0,x+y-1)
                    exact=x*y+sum(n-i for i in range(u))-x*y+B(n-u)
                assert exact<=predicted(n,n-x,n-y)
                if h==r:assert exact==predicted(n,n-x,n-y)
print(ops)
