from ladder853 import *
from itertools import product
for n in range(2,8):
    F={(1,-i) for i in range(2,n+1)}|{(-1,i) for i in range(2,n+1)}
    V=range(1,2*n)
    x=dict.fromkeys(V,False);y=dict.fromkeys(V,True)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=len(V))]
    assert {sum(z.values()) for z in grid if valid(z,F)}==set(range(2*n))
    data=blocks(x,y,F,{j:(j,) for j in V},Budget())
    assert data[1]==n
    assert max(map(len,order(x,y,F,data[0],Budget())))==n
states={'0000','1000','0110','1110','1001','1101','1111'}
dist={'0000':0}
for i in range(6):
    for a in list(dist):
        for b in states:
            if sum(u!=v for u,v in zip(a,b))==1:dist.setdefault(b,i+1)
assert dist['1110']==5
print('7 gaps checked')
