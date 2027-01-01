from math import comb
from functools import cache
from order_blocks import Work
W=Work()
@cache
def binom(n):
    r=[1]
    for k in range(n):r.append(r[-1]*(n-k)//(k+1))
    return r
# Source -1 empty, 0..n nonempty without top, n+s with s>0 tops.
def middle(n,x,k,overlap):
    rebuild=1+max(1,k)
    fill=1+max(1,n-k)
    if x==-1:return min(max(1,k),fill)
    if x<=n:return min(x+k-2*overlap,rebuild,fill)
    return min(n-k if k<n else min(x-n,2),rebuild)
def upper(n,x,k,overlap):
    if x<=n:return k
    return min(x-n+k-2*overlap,1+k)
def mean(n,m,x):
    total=int(x!=-1)
    s=x if 0<=x<=n else 0
    W.charge("middle",(s+1)*(n-s+1))
    for i,u in enumerate(binom(s)):
        for j,v in enumerate(binom(n-s)):
            total+=u*v*middle(n,x,i+j,i)
    s=max(0,x-n)
    W.charge("upper",(s+1)*(m-s+1))
    for i,u in enumerate(binom(s)):
        for j,v in enumerate(binom(m-s)):
            if i+j:total+=u*v*upper(n,x,i+j,i)
    return total
def solve(n,m):
    count=2**n+2**m
    S={x:mean(n,m,x) for x in range(-1,n+m+1)}
    opt=min(S.values())
    worst={x:max(S[x]-opt,count*int(x!=-1),count*(m-max(x-n,0)))for x in S}
    return min(worst.values()),count,min(worst,key=worst.get),min(S,key=S.get),min(S[x] for x in S if x>n)-opt
def large(n,m):
    uppermin=min(mean(n,m,n+j) for j in range(1,m+1))
    return uppermin-mean(n,m,n//2),2**n+2**m
