from cut270 import *
from random import Random
r=Random(270)
w=Work()
for t in range(400):
    n=r.randint(2,6)
    X=(1<<n)-1
    bad={(i,j):r.randrange(16)for i,j in product(range(n),repeat=2)if i!=j and r.randrange(4)}
    def separated(m):
        E={k for k,e in bad.items()if not e or e&m}
        G={0}
        for _ in range(n):
            G|={j for i in G for j in range(n)if (i,j)not in E or (j,i)not in E}
        return len(G)<n
    assert splits(X,X,bad,w)=={m for m in range(16)if separated(m) and all(not separated(m^b)for b in bits(m))}
print(400,w)
for n in [2,4,8]:
    # Two dense balanced components. Each crossing cell has one of n disjoint two-name lists.
    X=(1<<(2*n))-1
    bad={(i,j):3<<(2*(i%n))for i,j in product(range(2*n),repeat=2)if i//n!=j//n}
    assert len(splits(X,X,bad,w))==2**n
    assert not splits(X,X,{},w)
print(w)
