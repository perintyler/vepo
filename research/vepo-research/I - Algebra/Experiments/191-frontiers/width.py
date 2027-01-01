from input import *
from progress import _bits
def width(g,order):
    full=(1<<len(g))-1
    last=0
    sizes=[]
    for i in order:
        full^=1<<i
        sizes.append(last.bit_count())
        last=sum(1<<j for j in _bits(last|1<<i) if g[j]&full)
    return max(sizes),sum(2<<x for x in sizes)
for seq in (F,list(range(len(jobs)))):
    g=graph(seq);n=len(g)
    print(n,sorted([v.bit_count() for v in g],reverse=True)[:20])
    for order in [list(range(n)),list(reversed(range(n))),sorted(range(n),key=lambda i:-g[i].bit_count())]:
        print(width(g,order))
    rem=(1<<n)-1
    frontier=0;order=[]
    while rem:
        def score(i):
            left=rem^(1<<i)
            return sum(bool(g[j]&left) for j in _bits(frontier|1<<i)),-(g[i]&frontier).bit_count(),(g[i]&left).bit_count()
        i=min(_bits(rem),key=score)
        order.append(i)
        rem^=1<<i
        frontier=sum(1<<j for j in _bits(frontier|1<<i) if g[j]&rem)
    print(width(g,order))
