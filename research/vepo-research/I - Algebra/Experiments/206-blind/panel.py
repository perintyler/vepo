from input import *
from cutrank import family
from progress import _bits
from ports import Ports
p=Ports(d)
n=len(d)
from warm import Warm
from random import Random
rng=Random(205)
budget=250000
rows=1000000
pairs=4000000
print(TIP)
for blocks in [2,3,4,5,6,8]:
    a=sum(1<<i for i in range(n) if (i*blocks//n)%2==0)
    for s in (a,p.full^a):
        h=Warm(d,s,rows,pairs,budget)
        budget-=h.calls;rows-=h.rows;pairs-=len(h.keys)**2
        from warm import grouped
        from blind import square,table
        edges=square(h.edges)
        clique,colors=grouped(edges,h.intervals)
        assert all(edges[i]>>j&1 for i in clique for j in clique if i!=j)
        assert all(colors[i]!=colors[j] for i,g in enumerate(edges) for j in _bits(g))
        try:tab=table(h,colors)
        except ValueError:tab=None
        if tab is None:
            from blind import contract
            colors,calls=contract(h,budget)
            budget-=calls
        print(blocks,len(h.keys),len(h.groups),len(clique),max(colors)+1,tab is not None,flush=True)
print(budget,rows,pairs)
