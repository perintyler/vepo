from itertools import combinations,product
from math import comb,prod
from collections import deque

units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def valid(q):
    p=[0]+[(i-1,i+1,i+2,max(0,i-2))['LABR'.index(x)] for i,x in enumerate(q,1)]
    for x in p:
        for _ in q:x=p[x]
        if x:return False
    return True
def rows(n):return ['LABR']*(n-2)+['LAR','LR']
def dist(N,k,robust):
    s='L'*n
    t='R'+s[1:]
    Q=deque([s])
    d={s:0}
    while Q:
        p=Q.popleft()
        if p==t:return d[p]
        for q,b,c in N[p]:
            if q not in d and b<=k and (not robust or c):
                d[q]=d[p]+1
                Q.append(q)
for n in range(3,7):
    A=rows(n)
    charge(prod(map(len,A)))
    N={''.join(q):[] for q in product(*A) if valid(q)}
    charge(comb(len(N),2))
    for p,q in combinations(N,2):
        if any(abs(r.index(i)-r.index(j))>1 for r,i,j in zip(A,p,q)):continue
        size=sum(i!=j for i,j in zip(p,q))
        ok=all(''.join(w) in N for w in product(*(sorted({i,j}) for i,j in zip(p,q))))
        N[p].append((q,size,ok))
        N[q].append((p,size,ok))
    h=[dist(N,k,False) for k in (1,2,n)]+[dist(N,n,True)]
    print(n,len(N),h)
    assert h[0]==n*n+3*n-7 and h[2]<=6*n and h[3]>=n*(n-1)//2

def stage(i,n):
    a=list('L'*i+'R'*(n-i))
    for ch in rows(n)[i-1][1:]:
        b=a[:]
        b[i-1]=ch
        if ch=='B':
            for j in range(i+2,n+1,2):
                b[j-1]=rows(n)[j-1][-2]
        yield ''.join(b)
for n in range(3,61):
    charge(6*n)
    W=['L'*n]+[q for i in range(n,1,-1) for q in stage(i,n)]
    W=W+list(stage(1,n))+['R'+q[1:] for q in W[-2::-1]]
    assert all(map(valid,W)) and len(W)-1<=6*n
    assert all(abs(r.index(x)-r.index(y))<=1 for p,q in zip(W,W[1:]) for r,x,y in zip(rows(n),p,q))
    assert W[-1]=='R'+'L'*(n-1)
    if n in (3,9,60):print('sweep',n,len(W)-1,sum(x!=y for p,q in zip(W,W[1:]) for x,y in zip(p,q)))
print('units with replay',2*units)
