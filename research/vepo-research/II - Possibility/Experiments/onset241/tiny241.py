from relation241 import *
from atomic_groups import Groups
from collections import Counter
rng=Random(241)
w=Work()
stat=Counter()
for rep in range(96):
    d=rng.randint(1,4)
    s=[rng.randint(1,3)for i in range(d)]
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(d)for i in range(j)if not rng.randrange(3)])
    k=rng.randint(0,5)
    A=[[rng.randint(-6,6)for _ in range(d)]for _ in range(rng.randint(1,4))]
    q,P,B,L,f,c=onset(g,s,A,k,w)
    I=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    D=dict.fromkeys(I,0)
    V=[]
    dist={(x,y):k*changes(s,x,y)for x in I for y in I}
    for t in range(1,B+P+3):
        for row in A:
            w.charge('dp',len(I)**2)
            D={x:dot(row,x)+max(v-dist[x,y]for y,v in D.items())for x in I}
        V.append(max(D.values())-c*t)
        if t>=B+P:assert V[-1]==V[-1-P]
    stat[q,P]+=1
print(w,stat)
