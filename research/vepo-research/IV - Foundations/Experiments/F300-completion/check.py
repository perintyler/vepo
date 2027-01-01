from fractions import Fraction as F
from random import Random
from itertools import combinations
from collections import defaultdict
from bisect import bisect_right
rng=Random(300)
cost=0
def tick(n=1):
    global cost
    assert cost+n<=1300000
    cost+=n
def hull(P):
    C=[]
    for u,v in sorted(set(P),reverse=True):
        if C and C[-1][1]>=v:continue
        while len(C)>1:
            a,b=C[-2]
            x,y=C[-1]
            if (x-a)*(v-y)>(y-b)*(u-x):break
            C.pop()
        C.append((u,v))
    return C
def prune(P,mode):
    H=hull(P)
    if mode=='greedy':return [max(H,key=sum)]
    if mode=='exact':return H
    D={}
    for x in H:
        j=bisect_right(scale,x[0])
        if j not in D or D[j][1]<x[1]:D[j]=x
    return list(D.values())
def combine(op,a,b):
    x,y=a
    u,v=b
    if op=='and':return x*u,y+v-y*v
    return x+u-x*u,y*v
def dp(node,mode):
    if type(node)==int:return {0:[(0,0)],1:[(p[node],1-p[node])]}
    op,a,b=node
    A=dp(a,mode);B=dp(b,mode)
    P=defaultdict(list)
    for i,X in A.items():
        for j,Y in B.items():
            tick(len(X)*len(Y))
            P[i+j].extend(combine(op,x,y) for x in X for y in Y)
    return {k:prune(v,mode) for k,v in P.items()}
def truth(node,x):
    if type(node)==int:return (x>>node)&1
    op,a,b=node
    l=truth(a,x);r=truth(b,x)
    return (l&r) if op=='and' else (l|r)
def sample(n):
    q=list(range(n))
    while len(q)>1:
        j=rng.randrange(len(q)-1)
        q[j:j+2]=[(rng.choice(['and','or']),q[j],q[j+1])]
    return q[0]
def direct(node,n):
    # Probability all completions agree from full assignments.
    full=(1<<n)-1
    tick(4**n)
    vals=[truth(node,x) for x in range(full+1)]
    prob=[1]*(full+1)
    for x in range(full+1):
        for j in range(n):prob[x]*=p[j] if x>>j&1 else 1-p[j]
    best=[0]*(n+1)
    for mask in range(full+1):
        u=sum(prob[x] for x in range(full+1) if vals[x&mask]==vals[x|(full^mask)])
        k=mask.bit_count()
        best[k]=max(best[k],u)
    return best
bad=loss=0
worst=F(1)
case=None
panels=0
for n,trials in [(4,25),(5,30),(6,40),(7,28),(8,6)]:
    for trial in range(trials):
        node=sample(n)
        p=[F(rng.randint(1,9),10) for _ in range(n)]
        if trial==0:p=[F(1,1024)]*n
        eps=F(1,2)
        u=F(1)
        scale=[]
        while u>=min(min(x,1-x) for x in p)**n:
            scale.append(u)
            u/=1+eps/(n-1)
        scale.append(u)
        scale.reverse()
        opt=direct(node,n)
        for mode in ('exact','greedy','trim'):
            A=dp(node,mode)
            for k,v in enumerate(opt):
                got=max(map(sum,A[k]))
                if mode=='exact':
                    panels+=1
                    assert got==v
                if mode=='trim':
                    assert v*(1-eps)<=got<=v
                    loss+=int(got<v)
                if mode=='greedy' and got<v:
                    bad+=1
                    if got/v<worst:
                        worst=got/v
                        case=(node,p,k,v,got)
    print(n,panels,bad,loss,cost,flush=True)
print(worst,case)
