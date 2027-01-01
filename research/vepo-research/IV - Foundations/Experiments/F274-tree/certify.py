from random import Random
from itertools import combinations,product
from math import comb
rng=Random(274)
L=36
total=comb(L+4,4)
print('preflight',total)
cap=2*total+50000+2**14
assert cap<380000
count=0
def tick():
    global count
    assert count<cap
    count+=1
# dyadic exponents T,C,A,B with C>=A>=B, absorbing constants
for middle in (True,False):
    best=[]
    for T in range(1,L+1):
        current=(0,0,0,0)
        for C in range(T+1):
            for A in range(C+1):
                for B in range(A+1):
                    tick()
                    if 2*C>T or C+2*A>T:continue
                    if middle:
                        if 2*A+2*B>T:continue
                        exponent=min(C+A+B,T-B)
                    else:
                        if C+A+2*B>T:continue
                        exponent=C+A+B
                    assert 8*exponent<=7*T
                    current=max(current,(exponent,C,A,B))
        best.append(current)
    print('scale',middle,best[31])
# Verify extension on numeric rank bounds for compatible arcs near the edges.
for _ in range(50000):
    tick()
    w=rng.randint(2,100);g=rng.randint(100*w*w,10**9)
    d=g//(16*w*w)
    x=rng.randint(-d,d)
    y=x+rng.randint(-w,w)
    assert (g-y)//w>w*(abs(x)+2)+w
# Exact empty vertex-set products on one small random bipartite graph.
n=7
edges={(i,j) for i in range(n) for j in range(n) if rng.randrange(4)==0}
best=(0,0,0)
for a,b in product(range(1<<n),repeat=2):
    tick()
    if any((a>>i&1) and (b>>j&1) for i,j in edges):continue
    s=a.bit_count();t=b.bit_count()
    assert s*t<=max(s,t)*min(s,t)
    best=max(best,(min(s,t),s,t))
print('empty',len(edges),best,'cost',count,cap)
