from cost201 import *
for n in [225,226,227]:
    q=mean(n,2,n+1)-mean(n,2,112)
    print(n,q,2**n+4,q/(2**n+4))
    assert (q>2**n+4)==(n!=226)
print(W)
