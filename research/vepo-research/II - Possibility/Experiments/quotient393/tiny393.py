from quotient393 import *
from random import Random
from collections import deque
def reachable(N,i):
    todo=deque([i]);dist={i:0}
    while todo:
        v=todo.popleft()
        for j in range(len(N)):
            if j not in dist and N[v]>>j&1:
                todo.append(j);dist[j]=dist[v]+1
    return dist
w=Work()
for c in range(2,9):
    t=(c-1).bit_length();M=[i//2 for i in range(2*c)]
    H=[]
    for i in range(2*c):
        for j in range(i+2,2*c):
            d=i//2^j//2
            M[i]|=1<<t;M[j]|=2<<t;H.append((d&-d)|(3<<t));t+=2
    N=graph(M,H,w)
    assert reachable(N,0)[2*c-1]==2*c-1
print("tight",7)
def check(F,n):
    bad=set()
    for x in F:
        for y in F:
            if (x^y).bit_count()>2 and not any(z not in (x,y)and (x^z)&(y^z)==0 for z in F):
                bad.add(x^y)
    H={h for h in bad if not any(g!=h and g&h==g for g in bad)}
    Q=0
    for h in H:Q|=h
    cases=0
    for mask in range(1<<n):
        for fixed in {x&mask for x in F}:
            A=[x for x in F if x&mask==fixed]
            S=sorted({x&Q for x in A})
            N=graph(S,H,w)
            direct=[sum(1<<j for j,y in enumerate(A)if (x^y).bit_count()<=2)for x in A]
            for i,x in enumerate(A):
                r=reachable(direct,i)
                t=reachable(N,S.index(x&Q))
                assert {A[j] for j in r}=={y for y in A if S.index(y&Q)in t}
                cases+=len(A)
    return cases
r=Random(393)
print("checked",sum(check(r.sample(range(32),r.randint(1,15)),5)for _ in range(32)),w)
