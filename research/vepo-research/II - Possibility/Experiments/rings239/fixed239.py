from wires238 import *
from math import lcm
from itertools import product

def build(word):
    assert not word[0]
    steps=[]
    for a,b in zip(word,word[1:]+word[:1]):
        steps.extend([1]*6 if a==b else [2,1,1,1,1])
    d=len(steps)
    assert d%2==0
    start=[]
    u=0
    for h in steps:
        start.append(u)
        u+=h
    active=[{(u+j)%6 for j in range(h+1)}for u,h in zip(start,steps)]
    rules=[]
    A=[[0]*d for _ in range(6)]
    base=0
    for i,ph in enumerate(active):
        pin=1-i%2
        for t in range(6):
            if t not in ph:
                A[t][i]=3*(2*pin-1)
                base+=3*pin
            elif (t+1)%6 not in ph or (t-1)%6 not in ph:
                A[t][i]=1-2*pin
                base-=pin
    for i,ph in enumerate(active):
        j=(i+1)%d
        lo,hi=(i,j)if not i%2 else (j,i)
        rules.append((-hi-1,lo+1))
        t,=ph&active[j]
        A[t][lo]-=1
        A[t][hi]+=1
    assert all(abs(x)<=3 for r in A for x in r)
    return Groups(list(range(d)),rules),A,base,active

def predict(word,n,base):
    return n*base+2*len(word)-sum(a!=word[(i+n)%len(word)]for i,a in enumerate(word))

def forced(g,A,active,n,word):
    path=[]
    x=0
    for t in range(6*n):
        y=0
        for i,ph in enumerate(active):
            if t%6 not in ph:
                v=1-i%2
            elif (t-1)%6 in ph:
                if t:v=(x>>i)&1
                else:
                    j=(i+1)%len(active)
                    assert t in active[j]
                    v=j%2
            else:
                j=(i-1)%len(active)
                assert t%6 in active[j]
                v=(x>>j)&1 if t else i%2
            y|=v<<i
        assert all(not g.pred[b]&~y for b in bits(y))
        x=y
        path.append(x)
    if n%len(word)==0 and sum(word)==1:
        assert len(set(path[::6]))==min(n,len(word))
    return path
