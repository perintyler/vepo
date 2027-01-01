"""Acyclic nonnegative series. Experiments use numbered topological states."""
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations_with_replacement
from math import prod, comb

def cleaned(v):
    return {i:x for i,x in v.items() if x}

def dot(v,b):
    return sum(x*b.get(i,0) for i,x in v.items())

def add(v,u,weight):
    if weight:
        for i,x in u.items():
            v[i]=v.get(i,0)+weight*x

def step(T,v,c):
    rows={}
    for i,x in v.items():
        for a,j,w in T[i]:
            r=rows.setdefault(a,{})
            r[j]=r.get(j,0)+w*x
            c['edges']+=1
    return {a:cleaned(r) for a,r in rows.items()}

def summed(T,v,c):
    r={}
    for i,x in v.items():
        for a,j,w in T[i]:
            r[j]=r.get(j,0)+w*x
            c['edges']+=1
    return cleaned(r)

def hist(A,c):
    T,v,b=A
    result={}
    for n in range(len(T)):
        y=dot(v,b)
        if y:
            result[n]=y
        v=summed(T,v,c)
        if not v:
            break
    return result

def divide(S,B):
    if not B or not S:
        return None
    q=max(B)
    R=dict(S)
    P={}
    for n in range(max(S),q-1,-1):
        v,t=divmod(R.get(n,0),B[q])
        if t or v<0:
            return None
        if v:
            P[n-q]=v
            for i,x in B.items():
                R[n-q+i]=R.get(n-q+i,0)-v*x
    if not P or any(R.values()):
        return None
    return P

def boundary(T,b,B,c):
    q=max(B)
    r={}
    inv=[]
    for k in range(len(T)):
        if k>=q:
            t=k-q
            weight=Fraction(int(t==0)-sum(inv[t-q+j]*v for j,v in B.items()
                                         if j<q and t>=q-j),B[q])
            inv.append(weight)
            add(r,b,weight)
            c['boundary']+=len(b)
        b=summed(T,b,c)
        if not b:
            break
    return cleaned(r)

def recover(A,B,c):
    T,v,b=A
    P=divide(hist(A,c),B)
    if P is None:
        return None
    rev=[[] for _ in T]
    for i,row in enumerate(T):
        for a,j,w in row:
            rev[j].append((a,i,w))
    return (T,v,boundary(T,b,B,c)),(T,boundary(rev,v,P,c),b)

def independent(basis,features,c):
    while features:
        i=min(features)
        if i not in basis:
            if len(basis)>=10000 or len(features)>100000:
                raise OverflowError('basis guard')
            basis[i]={k:Fraction(x,features[i]) for k,x in features.items()}
            c['basis']+=1
            return True
        c['axpy']+=len(basis[i])
        add(features,basis[i],-features[i])
        features=cleaned(features)
    return False

def lift(v,d,c):
    if comb(len(v)+d,d)>100000:
        raise OverflowError('feature guard')
    keys=sorted(v)
    result={}
    for r in range(1,d+1):
        for idx in combinations_with_replacement(keys,r):
            result[idx]=prod(v[j] for j in idx)
    c['features']+=len(result)
    return result

def check(v,advance,output,cap,c):
    # Each work item is an actual reached row, never a linear combination.
    basis={}
    queue=deque([(v,())])
    while queue:
        z,path=queue.popleft()
        value=output(z)
        c['observations']+=1
        if not 0<=value<=cap or int(value)!=value:
            return path,value
        if independent(basis,lift(z,cap+1,c),c):
            for a,x in advance(z).items():
                if x:
                    queue.append((x,path+(a,)))
    return None

def bounded(A,cap,c):
    T,v,b=A
    return check(v,lambda r:step(T,r,c),lambda r:dot(r,b),cap,c)

def product_check(A,P,Q,c):
    T,v,b=A
    alpha,beta=Q[1],P[2]
    n=len(T)
    def join(x,y):
        add(y,alpha,dot(x,beta))
        return {**x,**{i+n:w for i,w in y.items() if w}}
    def split(z):
        return ({i:w for i,w in z.items() if i<n},{i-n:w for i,w in z.items() if i>=n})
    def advance(z):
        x,y=split(z)
        left=step(T,x,c)
        right=step(T,y,c)
        return {a:join(left.get(a,{}),right.get(a,{})) for a in left.keys()|right.keys()}
    def output(z):
        x,y=split(z)
        return dot(y,b)-dot(x,b)
    return check(join(v,{}),advance,output,0,c)

def solve(A,B,cap,c):
    if bounded(A,cap,c) is not None:
        return 'cap'
    pair=recover(A,B,c)
    if pair is None:
        return 'profile'
    P,Q=pair
    if product_check(A,P,Q,c) is not None:
        return 'product'
    if bounded(P,cap,c) is not None or bounded(Q,cap,c) is not None:
        return 'range'
    return 'yes'

def value(A,word,c):
    T,r,b=A
    for a in word:
        r=step(T,r,c).get(a,{})
    return dot(r,b)
