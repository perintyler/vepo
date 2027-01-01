from series import *
from trace_product import factor_counts
from itertools import product
from random import Random

def trie(s):
    edges=[{}]
    final={}
    for word,count in s.items():
        i=0
        for x in word:
            if x not in edges[i]:
                edges[i][x]=len(edges)
                edges.append({})
            i=edges[i][x]
        final[i]=count
    return [[(a,j,1) for a,j in row.items()] for row in edges],{0:1},final

def trial(s,B,c):
    A=trie(s)
    expected=factor_counts(s,B)
    got=solve(A,B,max(s.values()),c)
    c[got]+=1
    assert bool(expected)==(got=='yes'),(s,B,expected,got)
    if expected:
        for select,part in zip(recover(A,B,c),expected):
            for w,x in part.items():
                assert value(select,w,c)==x
    assert solve(A,B,max(s.values())-1,c)=='cap'

words=[tuple(t) for n in range(3) for t in product((0,1),repeat=n)]
c=Counter()
for counts in product(range(3),repeat=len(words)):
    s={w:v for w,v in zip(words,counts) if v}
    if s:
        for h in ({0:1,1:1},{1:2}):
            trial(s,h,c)
print(c,flush=True)
rng=Random(620)
for _ in range(500):
    s={tuple(rng.choices((0,1),k=rng.randint(0,5))):rng.randint(1,3) for _ in range(7)}
    B=Counter(rng.choices(range(4),k=rng.randint(1,4)))
    trial(s,B,c)
print(c)
