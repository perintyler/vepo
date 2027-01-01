from itertools import combinations_with_replacement,product
from math import isqrt
ops=0
def step(z):
    global ops
    assert ops+z<=300000
    ops+=z
def path(Q):
    n=len(Q)
    step(n*(n+1)*(n+2)//2)
    dp=[[0]*(n+2) for _ in range(n+2)]
    for row in Q:
        H=max(row,default=0)
        prefix=[0]
        for j in range(1,n+1):prefix.append(prefix[-1]+(j in row))
        nxt=[[-10**6]*(n+2) for _ in range(n+2)]
        for a in range(1,n+2):
            for b in range(1,n+2):
                top=max(nxt[a-1][b],nxt[a][b-1])
                if a<=b and prefix[b-1]==prefix[a-1]:
                    top=max(top,dp[a][b]+len(row)+b-a+(max(H,b-1) if b>a else H))
                nxt[a][b]=top
        dp=nxt
    return dp[-1][-1]
def direct(Q):
    n=len(Q)
    labels={}
    for g in combinations_with_replacement(range(1,n+2),n):
        step(1)
        a=tuple(sum(g[i]>k for k in row) for i,row in enumerate(Q))
        labels.setdefault(a,[]).append(g)
    peak=0
    for cases in labels.values():
        score=0
        for i,row in enumerate(Q):
            vals=[g[i] for g in cases]
            need=row|set(range(min(vals),max(vals)))
            score+=len(need)+max(need,default=0)
        peak=max(peak,score)
    return peak
for n in (1,2,3):
    best=10**6
    for mask in range(1<<(n*n)):
        Q=[{j+1 for j in range(n) if mask>>(i*n+j)&1} for i in range(n)]
        score=path(Q)
        assert score==direct(Q)
        best=min(best,score)
    print('exact before outer costs',n,best,ops)
for m in (2,3,6,10,13,16,19):
    n=3*m
    Q=[set() for i in range(n)]
    for i in range(1,m+1):
        Q[3*i-1]=set(range(2*m+i,n+1,3))
    for i in range(isqrt(m),m+1,isqrt(m)):
        Q[3*i-1]=set(range(1,n+1))
    score=path(Q)
    assert score<=n*n*49/54+10*n*(isqrt(m)+1)
    print('sparse',n,score,ops)
