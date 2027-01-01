from pathlib import Path
from collections import Counter,defaultdict
from random import Random
from itertools import combinations
from fractions import Fraction
rng=Random(861)
def rank(columns):
    base={}
    for row in columns:
        v=list(map(Fraction,row))
        for j in base:
            if v[j]:v=[a-b*v[j] for a,b in zip(v,base[j])]
        lead=next((j for j,x in enumerate(v) if x),None)
        if lead is not None:base[lead]=[x/v[lead] for x in v]
    return len(base)
def states(s,vals):
    p=[0]*4
    for c in s:
        yield tuple(p)
        p[int(c)]=(p[int(c)]+1)%s.count(c)
def cols(s):
    V=[[rng.randrange(2,99) for i in range(s.count(str(j)))] for j in range(4)]
    for p in states(s,V):
        v=[1]
        for i,j in enumerate(p):v=v+[x*V[i][j] for x in v]
        yield v
C=Counter()
for s in Path(__file__).with_name('cycles.txt').read_text().splitlines()[:-1]:
    cut=min(sum((x in t)!=(y in t) for x,y in zip(s,s[1:]+s[:1])) for t in ('01','02','03'))
    v=list(cols(s))
    r=rank(v)
    z=rank(v+[[0]*15+[1]])
    C[len(s),cut,r,z]+=1
print(C)
