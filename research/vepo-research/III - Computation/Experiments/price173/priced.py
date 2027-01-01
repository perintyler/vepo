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
from fractions import Fraction
from pathlib import Path
import json
price=Fraction(sys.argv[1].replace('_','/'))
X=1<<34
WEIGHT=2*(price.denominator*X+32768)
T=price.numerator*X+1
INF=1<<100
def decode(z):
    primary,t=divmod(z,2*X)
    assert not t%2
    p,c=divmod(t//2,32768)
    assert primary==price.denominator*p+price.numerator*c
    return p,c
@cache
def opts(h,w,j):
    step('opts')
    L=[]
    for (r,c,B),rep in branches(h,j):
        step('candidate')
        v=(WEIGHT*r+T*c)*mass(h)
        for z,q in B:
            step('term')
            a=local(z,w[1:])
            if a>=INF:break
            v+=q*a
        else:L.append((v,r,c,B,rep))
    return tuple(sorted(L))
@cache
def local(h,w):
    step('local')
    if not w:return 0 if h==(0,()) else INF
    if 0 not in w and any(j not in w and (h[0]|union(h[1]))&j for j in SIDE):return INF
    return min((v[0] for j in (SIDE if not w[0] else [w[0]]) for v in opts(h,w,j)[:1]),default=INF)
def pair(h,g,w):
    return joint(min(h,g),max(h,g),w)
choices={}
@cache
def joint(h,g,w):
    step('pair')
    if not w:
        assert local(h,w)==local(g,w)==0
        return 0
    H,G=mass(h),mass(g)
    best=INF
    for j in (SIDE if not w[0] else [w[0]]):
        A,B=opts(h,w,j),opts(g,w,j)
        if not A or not B:continue
        for p,r,c,Y,act in A:
            if p*G+B[0][0]*H>=best:break
            for q,s,d,Z,other in B:
                step('try')
                low=p*G+q*H
                if low>=best:break
                low+=abs(c-d)*T*H*G
                if low>=best:continue
                for (x,i),(y,k) in product(Y,Z):
                    step('combine')
                    v=pair(x,y,w[1:])
                    if v>=INF:break
                    gap=v-(local(x,w[1:])*mass(y)+local(y,w[1:])*mass(x))
                    assert gap>=0
                    low+=gap*i*k
                    if low>=best:break
                else:
                    best=low
                    choices[h,g,w]=j,act,other
    return best
def show(w):return ''.join({3:'x',12:'y',0:'?'}[s] for s in w)

import json
from pathlib import Path
def idx(s):
    return [i for i in range(6) if s>>i&1]
rows=(5,5,6,9,10,10)
def state(u,a,m):
    required=union(rows[i] for i in idx(a))&~m
    def entry(r):
        edges=sorted((r[rows[i]&~m],i) for i in idx(u))
        return ((r[required],tuple(x for x,i in edges)),[i for x,i in edges],r)
    return min(map(entry,P))
def simulate(w,send,table):
    a=[0,0];u=[63,63];m=[0,0]
    tape=[]
    while w:
        C['replay']+=1
        assert C['replay']<=100000
        H=[state(u[i],a[i],m[i]) for i in range(2)]
        order=sorted(range(2),key=lambda i:H[i][0])
        key=(*[H[i][0] for i in order],w)
        j,*acts=choices[key]
        table[str(key)]=choices[key]
        assert not w[0] or j==w[0]
        q=[]
        for i,(f,b) in zip(order,acts,strict=True):
            h,T,r=H[i]
            assert f<1<<len(T) and not b&~(h[0]&j)
            for k in idx(f):
                assert u[i]>>T[k]&1
                u[i]^=1<<T[k]
                q.append(6*i+T[k])
            for x in [1,2,4,8]:
                if r[b]&x:
                    assert j&x and not m[i]&x
                    q.append(6*i+next(k for k in idx(a[i]) if rows[k]&x))
        assert len(set(q))==len(q)
        if q:
            live=send(j,q)
            for i in live:
                g,k=divmod(i,6)
                a[g]|=1<<k
                m[g]|=j&rows[k]
            tape.append((j,q))
        w=w[1:]
    assert u==[0,0]
    for i in range(2):assert m[i]==union(rows[k] for k in idx(a[i]))
    return sum(len(q) for j,q in tape)-12,len(tape)
def verify(name,w,z):
    table={}
    p=c=0
    for case in range(4096):
        a,b=simulate(w,lambda j,q:[i for i in q if case>>i&1],table)
        p+=a;c+=b
    assert (p,c)==decode(z)
    raw=json.dumps(table,sort_keys=True,separators=(',',':'))+'\n'
    Path(__file__).with_name(Path(__file__).stem+'-'+sys.argv[1]+'-'+name+'.json').write_text(raw)
    print(name,show(w),p+49152,c,len(table),len(raw),C,flush=True)
def score(p,c):return (p-49152)*WEIGHT+2*T*c
w=(0,)*6
a=pair(root,root,w)
assert a<=min(score(54450,21128),score(54528,17125))
print('adaptive half bound',decode(128*local(root,w)),flush=True)
verify('adaptive',w,a)
best=INF
words=sorted((128*local(root,(3,)+z),(3,)+z) for z in product(SIDE,repeat=5))
for v,w in words:
    if v>=best:break
    z=pair(root,root,w)
    print('fixed candidate',show(w),decode(z),flush=True)
    if z<best:
        best=z;win=w
assert a<=best<=score(54528,17125)
verify('fixed',win,best)

