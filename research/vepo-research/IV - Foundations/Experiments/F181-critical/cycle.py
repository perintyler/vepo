from check import arcs
from fractions import Fraction as F
n=len(arcs)
v=[[0]*n]
for t in range(n):
    v.append([max(w+v[-1][j] for j,w in row) for row in arcs])
m=max(min(F(v[n][i]-v[t][i],n-t) for t in range(n)) for i in range(n))
p=[0]*n
for _ in range(n):
    p=[max([0]+[w-m+p[j] for j,w in row]) for row in arcs]
assert all(p[i]>=w-m+p[j] for i,row in enumerate(arcs) for j,w in row)
graph=[[j for j,w in row if p[i]==w-m+p[j]] for i,row in enumerate(arcs)]
S=set(range(n))
while any(not set(graph[i])&S for i in S):
    S={i for i in S if set(graph[i])&S}
walk=[]
i=min(S)
while i not in walk:
    walk.append(i)
    i=min(set(graph[i])&S)
period=walk[walk.index(i):]
print('exact',m,m/729,'period',''.join(str(i&1) for i in period),'excess',F(1,4)-m/729)
