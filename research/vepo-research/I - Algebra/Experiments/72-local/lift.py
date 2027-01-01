from itertools import product
from linked import linked_difference
from collections import Counter
def upgrade(P,i):
    T=[]
    for x,g in P:
        if x=='a':
            T.extend([('a',g),('b',g)])
        else:
            T.extend([('a',(i,0)),('b',g),('a',g),('b',(i,0))])
    return T

def spell(P,x):
    return ''.join(t for t,g in P if g is None or x[g[0]]==g[1])
def plan(P):
    for t,g in P:
        if g is None:
            yield (t,)
        elif g[1]:
            yield (g[0],'',t)
        else:
            yield (g[0],t,'')

def lift(n):
    # base W = ba unless bits 0 and 1 both one
    A=[('b',None),('a',None)]
    B=[('b',(0,0)),('a',(1,1)),('b',(0,1)),('a',(1,0))]
    for i in range(2,n):
        s,t=(sum(x=='b' for x,g in p) for p in (A,B))
        A,B=upgrade(A,i),upgrade(B,i)
        if s<t:A += [('a',(i,0)),('b',(i,0))]*(t-s)
        elif s>t:B += [('a',(i,0)),('b',(i,0))]*(s-t)
    return A,B
if __name__=='__main__':
    for n in range(2,9):
        A,B=lift(n)
        maximum=0
        for x in product(range(2),repeat=n):
            a,b=spell(A,x),spell(B,x)
            assert len(a)==len(b)
            assert (a!=b)==all(x)
            maximum=max(maximum,len(a))
        C=Counter()
        if n<=5:
            w=linked_difference(plan(A),plan(B),nearest=True,work=C)
            assert w==dict.fromkeys(range(n),1)
        print(n,len(A),len(B),maximum,len(a),C,a[:16],b[:16])
