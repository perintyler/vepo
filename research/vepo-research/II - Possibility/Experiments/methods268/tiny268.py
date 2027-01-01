from colors268 import *
from random import Random
rng=Random(268)
w=Work()
for it in range(200):
    n=rng.randint(1,6)
    E={(i,j):{x for x in [0,1,2,4,8]if not rng.randrange(8)}for i in range(n)for j in range(n)}
    good={m for m in range(16)if any(len(C)>1 or any(not c&~m for c in E[C[0],C[0]])for C in scc({i:[j for j in range(n)if any(not c&~m for c in E[i,j])]for i in range(n)}))}
    assert cycles(n,E,w)==sorted(m for m in good if not any(z!=m and not z&~m for z in good))
print(200,w)
n=7
E={(i,i+1):{1<<(2*i),2<<(2*i)}for i in range(n)}
E[n,0]={0}
print('chain',len(cycles(n+1,E,w)),w)
