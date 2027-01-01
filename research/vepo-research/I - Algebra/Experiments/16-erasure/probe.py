from itertools import product
from math import comb

def prediction(g,c):
    if 0 in c or len(set(c))!=len(c): return False
    for i,m in enumerate(c):
        for k in set(g):
            rest=[j for j,s in enumerate(g) if s==k and j!=i]
            if rest and all(c[j]&~m==0 for j in rest): return False
    return True

def literal(g,c,q):
    seen={}
    for i in range(-1,len(g)):
        for labels in product(range(2),repeat=max(g)+1):
            want=tuple(None if j==i else labels[k] for j,k in enumerate(g))
            trace=[]
            for b in range(q):
                values=tuple(want[j] for j,v in enumerate(c) if v>>b&1)
                trace.append(None if None in values else values)
            if seen.setdefault(tuple(trace),want)!=want: return False
    return True

n=0
for s in ('00','01','000','001','012','0000','0001','0011','0012','0123'):
    g=list(map(int,s))
    for q in (1,2,3):
        solutions=0
        for c in product(range(1<<q),repeat=len(g)):
            n+=1
            good=literal(g,c,q)
            assert good==prediction(g,c)
            solutions+=good
        if len(set(g))==len(g):
            assert bool(solutions)==(len(g)<=comb(q,q//2))
        if all(g.count(x)>1 for x in g):
            assert bool(solutions)==(len(g)<=2**q-2)
        print(s,q,solutions)
print('batches',n)
for s in ('001122','000111','000000'):
    g=list(map(int,s))
    c=[1,6,2,5,3,4]
    assert literal(g,c,3)
    print(s,c)
x,y=[b'package p\nvar '+letter+b' = 0\n' for letter in (b'G',b'H')]
assert x.replace(b'G',b'H')==y
assert (b'var G ' in x)!=(b'var G ' in y)
print('literal guard',x,y)
