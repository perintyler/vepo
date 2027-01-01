from atomic_groups import Groups
from repeat235 import *
g=Groups([0,1],[(-2,1)])
w=Work()
for fee in (3,4,5,10,100,1000):
    A=[[fee+1,-3*fee-1],[-2*fee,3*fee-2]]
    assert cycle(g,[1,1],A,fee,Flow())[0]==0
    V=[0]*3
    for n in range(1,2*fee+1):
        for r in A:
            w.charge('transitions',9)
            V=[v+max(x-fee*abs(i-j)for j,x in enumerate(V))for i,v in enumerate([0,r[0],sum(r)])]
        assert max(V)==max(1,fee-n)
        if fee==4 and n<3:print(fee,n,V)
print(w)
