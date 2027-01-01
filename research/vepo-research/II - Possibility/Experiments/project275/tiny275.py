from project275 import *
from random import Random
r=Random(275)
w=Work()
for _ in range(125):
    V=[x for x in product(range(2),repeat=4)if r.randrange(3)]or [(0,)*4]
    R=[0]+[r.randrange(16)for x in V[1:]]
    H=[r.randint(1,4)for i in range(4)]
    A=Counter()
    for m in range(16):
        X={i for i,x in enumerate(R)if not x&~m}
        found={0}
        for k in range(1,5):
            while True:
                S={i for i in X-found if any(sum(a!=b for a,b in zip(V[i],V[j]))<=k for j in found)}
                if not S:break
                found|=S
            if found==X:
                A[k]+=prod((1<<n)-1 for i,n in enumerate(H)if not m>>i&1)
                break
    for order in [list(range(4)),r.sample(range(4),4)]:
        assert spectrum275(V,R,H,order,w,False)==A
print(125,w)
print(spectrum275(list(product(range(2),repeat=2)),[0,1,1,0],[1],[0],w))
print(spectrum275(list(product(range(2),repeat=4)),[0]*16,[],[],w))
