import sys
from collections import Counter
print(sys.version)
n=8
ids=range(n)
limit=18
work=Counter()
def color(i,j):
    assert work['lookups']<2950000
    work['lookups']+=1
    return (i+j)%n
def perm(i):
    if i<n//2:return i
    if i==n-1:return n//2
    return i+1
def gather(A,J):
    active=[i for i in ids if A>>i&1]
    cols=set()
    known=set()
    cells=[]
    def probe(i,j):
        cells.append((i,j))
        if A>>i&1:
            cols.add(j)
            if J>>j&1:known.add(color(i,j))
    for i in ids:
        j=min((j for j in ids if j not in cols),key=lambda j:(color(i,j) in known,j!=perm(i),j))
        probe(i,j)
    if active:
        for j in ids:
            if j not in cols:probe(min(active,key=lambda i:color(i,j) in known),j)
        assert len(cols)==n
        for j in ids:
            if J>>j&1:
                for i in active:
                    if color(i,j) not in known:probe(i,j)
            if len(known)==n:break
    assert len(cells)<=limit
    return len(cells)
hist=Counter()
part=int(sys.argv[1])
for A in range(part,256,3):
    for J in range(256):
        hist[gather(A,J)]+=1
print(part,sorted(hist.items()),work)
assert gather(7,73)==18 and gather(255,255)==9

