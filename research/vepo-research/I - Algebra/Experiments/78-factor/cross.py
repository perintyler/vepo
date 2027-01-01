from split import optimize_linked
from once import _emit
from collections import Counter
from itertools import product,permutations
from functools import cache
from random import Random

def grouped(p,k,h,e,w):
    cases=list(product(range(2),repeat=k))
    rows=tuple(_emit(p,{i for i,x in enumerate(c) if x}) for c in cases)
    @cache
    def best(rows,last,used):
        if not any(rows):return 0
        score=10**9
        for i in range(-1,k):
            if i!=-1 and used>>i&1:continue
            for bit in range(1+(i!=-1)):
                group=[j for j,x in enumerate(cases) if i==-1 or x[i]==bit]
                g=rows[group[0]]
                if not g or any(not rows[j] or rows[j][0]!=g[0] for j in group):continue
                nxt=tuple(a[1:] if j in group else a for j,a in enumerate(rows))
                prev,fixed=last
                new=used|(1<<prev) if i!=-1 and prev!=-1 and i!=prev else used
                cost=w[g[0]]+(0 if (i==-1 and fixed) or (i==prev and i!=-1 and not fixed) else h+(e if i!=-1 else 0))
                state=(prev,True) if i==-1 else (i,False)
                score=min(score,cost+best(nxt,state,new))
        return score
    return best(rows,(-1,False),0)

def realize(a,b,c,d,e,f,g,h):
    # Y1 prefix length a; X1 suffix length b; X0,X1 middle left c,d; Y0,Y1 middle right e,f; fixed g+h
    t=0
    def block(m):
        nonlocal t
        t+=m
        return tuple(range(t-m,t))
    A,B,C,D,E,F,G,H=map(block,(a,b,c,d,e,f,g,h))
    row=[[x+G+H+E+y,A+x+G+H+F+y] for x,y in ((C,()),(D,B))]
    split=[c+g,d+g+b]
    P=[r[0][:i] for r,i in zip(row,split)]
    Q=[w[split[0]:] for w in row[0]]
    parent=list(range(t))
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for i in (0,1):
        for j in (0,1):
            for s,r in zip(row[i][j],P[i]+Q[j]):
                parent[root(s)]=root(r)
    val=lambda w:tuple(map(root,w))
    if val(P[0])==val(P[1]) or val(Q[0])==val(Q[1]):return
    return [(0,val(P[0]),val(P[1])),(1,val(Q[0]),val(Q[1]))],[(1,(),val(A)),(0,val(C),val(D)),(val(G+H),),(1,val(E),val(F)),(0,(),val(B))]

rng=Random(781)
T=Counter()
for trial in range(100000):
    lens=tuple(rng.randint(1,7) if i in (0,1,6,7) else rng.randrange(7) for i in range(8))
    pair=realize(*lens)
    if not pair:continue
    p,q=pair
    weight={t:3 for g in p for w in g[1:] for t in w}
    if len(weight)==1:continue
    gap=lambda x,y:sum(1 for a,b in zip(x,y) if a==b)
    # if fixed a prefix or suffix in P, grouped might have natural edge.
    if any(a and b and (a[0]==b[0] or a[-1]==b[-1]) for i,a,b in p):continue
    T['probes']+=1
    c=sum(sum(weight[t] for w in (g if len(g)==1 else g[1:]) for t in w)+1 for g in q)
    w=grouped(p,2,1,0,weight)
    if w>c:
        print('FOUND',lens,p,q,w,c)
        break
    if T['probes']==8000:break
print(trial,T)
