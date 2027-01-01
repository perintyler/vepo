from input import *
from progress import _bits
from isolates import separate
g=graph(range(len(jobs)))
u=separate(g)
vs=[i for i in range(len(g)) if not u>>i&1]
g=graph(vs)
print(sum(x.bit_count() for x in g)//2,Counter(x.bit_count() for x in g))
print(sorted([(x.bit_count(),i) for i,x in enumerate(g)],reverse=True)[:32])
for mode in range(2):
    a=g[:]
    widths=[]
    for _ in a:
        v=min(range(len(a)),key=lambda i: (a[i]<0,a[i].bit_count()))
        s=a[v];widths.append(s.bit_count())
        for j in _bits(s):
            if mode:a[j]|=s
            a[j]&=~((1<<v)|(1<<j))
        a[v]=-1
    print(mode,Counter(widths))
