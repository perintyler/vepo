from corpus404 import *
from collections import defaultdict
def dictionary(names):
    d=defaultdict(list)
    for x in bits(MASK^1):
        n,j=divmod(x.bit_length()-2,4)
        w=names[n].encode()
        d[j,len(w)].append(w)
    return {k:tuple(v) for k,v in d.items()}
def samples(d,p):
    buckets=defaultdict(Counter)
    stats=Counter()
    for path,w in p.items():
        b=path.encode()
        parts=b.split(b'/')
        stats['splitbytes']+=len(b)*w
        for i,a in enumerate(parts):
            j=0 if len(parts)==1 else 1 if i==0 else 2 if i+1==len(parts) else 3
            stats['segments']+=w
            k=j,len(a)
            if k in d:
                buckets[k][a]+=w
                if a in d[k]:
                    stats['positive']+=w*len(a)
                    break
                stats['negative']+=w
    return buckets,dict(stats)
