from paths403 import *
from functools import cache
from itertools import permutations

MASK=0x67ffffffffe2222622223
def bits(m):
    while m:
        x=m&-m
        yield x
        m^=x
def profiles(root,names):
    ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
    for ref in REFS:
        files=fetch(ix,root,ref)
        paths=Counter(files.keys())
        corpus=Counter()
        for b in files.values():
            corpus.update(m[1].decode() for m in re.finditer(rb'"([a-zA-Z0-9_./-]{1,192})"',b))
        assert sum(corpus.values())<=1000000
        for label,p in [("paths",paths),("quotes",corpus)]:
            yield ref[:7]+label,p
def model(names,p,mask=MASK):
    c=Counter()
    for s,w in p.items():
        c[atoms(names,s)&mask]+=w
    return c
def score(c,q):
    return sum(w*next((i for i,x in enumerate(q,1) if x&r),len(q)) for r,w in c.items())
def baseline(mask,c,greedy):
    q=[]
    left=mask
    while left:
        x=min(bits(left),key=lambda x:(-sum(w for r,w in c.items() if r&x and (not greedy or not r&(mask^left))),x))
        q.append(x)
        left^=x
    return tuple(q)
def overlap(c):
    h=0
    for r in c:
        if r.bit_count()>1:
            h|=r
    return h
