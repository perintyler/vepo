from pair_gate import optimize
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from random import Random
used=0
def charge(q):
    global used
    assert used+q<=875000
    used+=q
rng=Random(346)
cases=gains=0
for n in range(2,9):
    N=1<<n
    bits=[1<<i for i in range(n)]
    pairs=[x|y for x,y in combinations(bits,2)]
    if n<=4:
        rows=[[1 if x not in pairs else int(t>>pairs.index(x)&1)
               for x in range(N)] for t in range(1<<len(pairs))]
    else:
        rows=[[rng.randrange(1,18) if rng.randrange(5)<i or x==0 else 0 for x in range(N)] for i in range(6)]
    for w in rows:
        cases+=1
        @cache
        def bellman(x,u):
            if u.bit_count()==1:
                return w[x]+w[x|u] if x.bit_count()==1 else 0
            charge(u.bit_count())
            return min(bellman(x,u^b)+bellman(x|b,u^b) for b in bits if b&u)
        p=optimize(n,tuple((x,y) for x,y in enumerate(w) if y))
        assert p.risk==Q(bellman(0,N-1),sum(w))
        assert sorted(p.order)==list(range(n))
        loss=0
        charge(2*N*n)
        for row in range(N):
            skip=p.order[-1]
            found=False
            x=0
            unseen=N-1
            for i in p.order:
                if i==skip:continue
                unseen^=bits[i]
                if row&bits[i]:
                    x|=bits[i]
                    if not found:
                        found=True
                        skip=p.parent[i]
            assert unseen==bits[skip]
            if x.bit_count()==1:loss+=w[row]
        fixed=[sum(y for x,y in enumerate(w) if (x&~b).bit_count()==1) for b in bits]
        assert Q(loss,sum(w))==p.risk<=p.fixed_risk==Q(min(fixed),sum(w))
        assert fixed[p.fixed_index]==min(fixed)
        gains+=p.risk<p.fixed_risk
    print(n,len(rows),used)
print("cases",cases,gains)
# A positive star forces one paid edge and isolates its center in the complement.
n=4096
w=tuple(((1<<i)|1,i) for i in range(1,n))
p=optimize(n,w+w)
charge(4*n)
assert p.risk==Q(2,n*(n-1))
assert p.fixed_risk==p.risk
assert sorted(p.order)==list(range(n))
print("units",used)

