from itertools import product
from math import log
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
for d in range(3,9):
    charge(2**d+(2**d-2)*2**(d-1))
    A=[[],[]]
    for x in product(range(2),repeat=d):A[sum(x)%2].append(x)
    for mask in range(1,2**d-1):
        i=next(i for i in range(d) if not mask>>i&1)
        for x in A[0]:
            y=x[:i]+(1-x[i],)+x[i+1:]
            assert y in A[1] and all(x[j]==y[j] for j in range(d) if mask>>j&1)
    for t in (2,10,100):
        charge(2**d)
        H=t**d
        Z=2**(d-2)*(H+1)
        co=[sum(t**(d-sum(x)) for x in group) for group in A]
        assert co[0]-co[1]==(t-1)**d
        assert co[0]<Z
        if t==100:print('exponents',d,*[round(log(Z/v),6) for v in co])
        L={3:6,4:4,5:3}.get(d)
        if L is not None:
            charge(2*len(A[0])**L)
            E=[sum(H**(L-max(map(sum,zip(*word)))) for word in product(group,repeat=L))
               for group in A]
            assert all(0<a<=b**L for a,b in zip(E,co))
            if t==100:print('finite',d,L,E[0]>E[1],round(E[0]/E[1],4))
print('units with replay',units*2)
