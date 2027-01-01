from collections import Counter
from functools import cache
from itertools import product
import sys
K=6
SIDE=(3,12)
C=Counter()
def step(key,n=1):
    assert sum(C.values())+n<=6000000
    C[key]+=n
    assert C['pair']+C['local']+C['branches']+C['opts']+C['canon']<400000
def subsets(m):
    j=m
    while True:
        yield j
        if not j:break
        j=(j-1)&m
def perm(m,a,b):
    return ((m&1)<<a)|((m&2)>>a)|((m&4)<<b)|((m&8)>>b)
P=[[perm(m,a,b) for m in range(16)] for a,b in product(range(2),repeat=2)]
@cache
def canon(n,U):
    step('canon')
    return min((r[n],tuple(sorted(r[v] for v in U))) for r in P)
root=canon(0,(5,5,6,9,10,10))
def mass(h):return 1<<len(h[1])
def union(U):
    b=0
    for v in U:b|=v
    return b
@cache
def branches(h,side):
    step('branches')
    n,U=h
    actions={}
    for fresh in subsets(mass(h)-1):
        step('sets')
        if any(not fresh>>(i-1)&1 and fresh>>i&1 and U[i-1]==U[i] for i in range(1,len(U))):continue
        rest=tuple(x for i,x in enumerate(U) if not fresh>>i&1)
        outcomes=Counter(union(x for i,x in enumerate(U) if live>>i&1) for live in subsets(fresh))
        step('masks',1<<fresh.bit_count())
        for buy in subsets(n&side):
            step('act')
            B=Counter()
            for a,count in outcomes.items():
                step('out')
                done=buy|(a&side)
                B[canon((n|a)&~done,tuple(x&~done for x in rest))]+=count
            key=buy.bit_count(),int(bool(buy|fresh)),tuple(sorted(B.items()))
            actions.setdefault(key,(fresh,buy))
    return tuple((key,rep) for key,rep in actions.items())
INF=(10**9,10**9)
# 0 denotes adaptive choice. Fixed words use 3 or 12 per symbol.
@cache
def opts(h,w,j):
    step('opts')
    L=[]
    for (r,c,B),rep in branches(h,j):
        step('candidate')
        p=r*mass(h);t=c*mass(h)
        for z,q in B:
            step('term')
            a,b=local(z,w[1:])
            if a>=INF[0]:break
            p+=q*a;t+=q*b
        else:L.append((p,t,r,c,B,rep))
    return tuple(sorted(L))
@cache
def local(h,w):
    step('local')
    if not w:return (0,0) if h==(0,()) else INF
    if 0 not in w and any(j not in w and (h[0]|union(h[1]))&j for j in SIDE):return INF
    return min((v[0:2] for j in (SIDE if not w[0] else [w[0]]) for v in opts(h,w,j)[:1]),default=INF)
def pair(h,g,w):
    return joint(min(h,g),max(h,g),w)
choices={}
@cache
def joint(h,g,w):
    step('pair')
    if not w:
        assert local(h,w)==local(g,w)==(0,0)
        return 0,0
    H,G=mass(h),mass(g)
    best=INF
    fixed=w[0]!=0
    for j in (SIDE if not fixed else [w[0]]):
        A,B=opts(h,w,j),opts(g,w,j)
        if not A or not B:continue
        for p,t,r,c,Y,act in A:
            if fixed and p>A[0][0] or p*G+B[0][0]*H>best[0]:break
            for q,u,s,d,Z,other in B:
                step('try')
                low=p*G+q*H
                if fixed and q>B[0][0] or low>best[0]:break
                if (low,max(t*G,u*H))>=best:continue
                a=(r+s)*H*G
                b=max(c,d)*H*G
                for (x,i),(y,k) in product(Y,Z):
                    step('combine')
                    v,l=pair(x,y,w[1:])
                    if v>=INF[0]:a=INF[0];break
                    a+=i*k*v;b+=i*k*l
                    if (a,b)>=best:break
                if (a,b)<best:
                    best=a,b
                    choices[h,g,w]=j,act,other
    return best
def show(w):return ''.join({3:'x',12:'y',0:'?'}[s] for s in w)
if __name__=='__main__':
    if sys.argv[1]=='fixed':
        vals={(3,)+z:local(root,(3,)+z) for z in product(SIDE,repeat=5)}
        assert min(vals.values())[0]==42
        for w,v in vals.items():
            if v[0]==42:
                ans=pair(root,root,w)
                assert ans[0]==84*64
                print(show(w),v,ans,choices[root,root,w],C,flush=True)
    else:
        w=(0,)*6
        print(local(root,w),C,flush=True)
        assert local(root,w)==(41,297)
        ans=pair(root,root,w)
        print(show(w),ans,choices[root,root,w],C,flush=True)
        assert 82*64<=ans[0]<=54512-12*4096
    print(C)
