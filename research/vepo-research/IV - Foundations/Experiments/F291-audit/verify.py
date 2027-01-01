from itertools import permutations,product
from functools import cache
def state(p):
    a,b,c,m,d,f,g=p
    return min(a,b),c,m,d
def need(p):
    a,b,c,m,d,f,g=p
    return tuple(max(1,t-2) for t in (max(a,b,c),m,d,f))
def positions(z):return tuple(z.index(c)+1 for c in 'ABCMDFG')
perms=list(permutations(range(1,8)))
P=positions('ABCMDGF')
Q=positions('GABCMDF')
grid=list(product(range(1,8),repeat=4))
cost=0
def tick(n):
    global cost
    assert cost+n<=1500000
    cost+=n
@cache
def step(S,kind):
    tick(len(grid)+len(perms))
    # Downward closure stores precisely the requirements some source meets.
    good=set(S)
    for z in reversed(grid):
        if z in good:
            for i,v in enumerate(z):
                if v>1:good.add(z[:i]+(v-1,)+z[i+1:])
    choices=[Q] if kind==2 else perms
    return frozenset(state(p) for p in choices if (not kind or p[5]==7) and need(p) in good)
def solve(bits):
    S=frozenset([state(P)])
    for b in (1,1,1)+bits+(1,2,1):
        S=step(S,b)
    return int(bool(S))
for k in range(2,13):
    tick(2**k)
    f={bits:solve(bits) for bits in product((0,1),repeat=k)}
    assert sum(f.values())==2**k-1 and not f[(1,)*k]
    # Each coordinate challenge from another supplier can read one input bit.
    rows={tuple(f[(1,)*j+(bits[j],)+(1,)*(k-j-1)] for j in range(k)) for bits in f}
    assert len(rows)==2**k
    print(k,sum(f.values()),len(rows),step.cache_info().misses,cost,flush=True)
for r in range(9):
    h=2**r
    tick(h*h)
    # Incompatibility is completeness of a union.
    full=h-1
    row={tuple(int(x|y==full) for y in range(h)) for x in range(h)}
    assert len(row)==h
    # With private positions and at least one unique to each party, failing
    # one's private positions adds the zero row.
    row.add((0,)*h)
    assert len(row)==h+1
    print('overlap',r,len(row),cost)
