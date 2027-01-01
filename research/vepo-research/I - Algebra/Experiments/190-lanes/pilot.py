from input import *
from events import _match
from progress import Ideals
d=h.base.index.down
for seq in (F,list(range(len(jobs)))):
    pairs=_match(seq,seq,lambda i,j:i!=j and d[j]>>i&1)
    after=dict(pairs)
    chains=[]
    for start in sorted(set(seq)-set(after.values())):
        c=[start]
        while c[-1] in after:c.append(after[c[-1]])
        chains.append(c)
    print(len(seq),len(chains),list(map(len,chains)))
    for b in (4,6,7,8,9):
        bins=[];masks=[]
        for i in seq:
            s=1<<i
            opts=[(Ideals(d,v|s).size,j) for j,v in enumerate(masks)]
            ranked=[((x-bins[j])/bins[j],x,j) for x,j in opts if x<=1<<b]
            if not ranked:
                masks.append(s);bins.append(2)
            else:
                _,x,j=min(ranked)
                masks[j]|=s;bins[j]=x
        print(b,len(bins),bins)
