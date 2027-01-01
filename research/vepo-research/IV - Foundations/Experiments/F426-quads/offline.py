from itertools import combinations, product
from math import comb
from collections import Counter
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def color(path):
    a=2*path[0]
    if len(path)==1: return a
    if len(path)==2: return a+path[1]
    assert len(path)==3
    return sorted(set(range(4))-{2-a,a+1-path[1]})[path[2]]

for n in (4,8,12,16,20):
    m=(n-1).bit_length()
    charge(n*n*m)
    probes=[[{y for y in range(n) if (x^y).bit_length()==i+1}
             for i in reversed(range(m))] for x in range(n)]
    shapes=Counter()
    for block in combinations(range(n),4):
        charge(4*(m+5))
        paths=[]
        interior=set()
        for x in block:
            paths.append(tuple((x>>i)&1 for i,s in zip(reversed(range(m)),probes[x]) if s.intersection(block)))
            if any(y<x for y in block) and any(y>x for y in block): interior.add(x)
        assert len({color(p) for p in paths})==4
        assert len(interior)==2
        assert [any(y<x for y in interior) for x in sorted(interior)]==[False,True]
        shapes[tuple(sorted(map(len,paths)))]+=1
    assert sum(shapes.values())==comb(n,4)
    print(n,sorted(shapes.items()),'nonempty probes',sum(bool(s) for row in probes for s in row))
middle=set(range(2,6))
splits=[]
for p in combinations(sorted(middle),2):
    charge(16)
    b=({0,6,*p},{1,7}|(middle-set(p)))
    signs=tuple((any(y<x for y in g),any(y>x for y in g)) for x in range(8) for g in b if x in g)
    if splits: assert signs==old
    old=signs
    splits.append(b)
coverage=Counter()
for c in product(range(4),repeat=8):
    charge(6)
    coverage[sum(all(len({c[x] for x in g})==4 for g in b) for b in splits)]+=1
assert max(coverage)<6
print('six splits coverage',sorted(coverage.items()))
print('charged incl replay',units*2)
