from recent278 import read,fetch
from transaction_spectrum import Lexical,fold,labels,Work
from pathlib import Path
from itertools import combinations,product
from collections import Counter,defaultdict
from math import prod
import sys,json
def samples(args):
    yield from read(args[:2])
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for a,folder in zip(['transfer139','midpoint174','history118'],args[2:],strict=True):
        ix=json.loads((root/a/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        yield label,[data[r]for r in refs]

class Inspect(Lexical):
    def _forbid(self,masks):
        bit=(1<<(len(self.demands)-1))if hasattr(self,'demands')else 0
        assert bit.bit_length()<=16000
        self.work.charge("products",1,100000)
        if not all(masks.values()):return
        b=tuple(sorted((i,m)for i,m in masks.items()if m!=self.full))
        assert len(b)>=2
        if b not in self.boxes:self.tags[b]=bit
        elif self.tags[b]:self.tags[b]=self.tags[b]|bit if bit else 0
        self.boxes.add(b)
    def __init__(self,donors,w):
        self.tags={}
        self.paths=sorted(set().union(*donors))
        assert len(self.paths)<=220 and len(donors)<=16
        self.V=[[d.get(p,b'')for d in donors]for p in self.paths]
        self.S=tuple(sum(1<<r.index(v)for v in set(r))for r in self.V)
        super().__init__(self.V,w)
    def cells(self,w):
        Z=defaultdict(dict)
        for ((i,x),(j,y)),h in self.tags.items():
            T=Z[i,j]
            for pair in product(labels(x&self.S[i]),labels(y&self.S[j])):
                w.charge("cells",1,100000)
                T[pair]=(T.get(pair,0)|h)if T.get(pair)!=0 and h else 0
        return Z
def max_tree(X,subsets,w):
    target=sum(m.bit_count()-1 for m in subsets)
    U=X&-X
    edges=[]
    cost=0
    while U!=X:
        w.charge("score",U.bit_count()*(X^U).bit_count()*(1+len(subsets)))
        v,a,b=max((sum((m>>a)&(m>>b)&1 for m in subsets),a,b)for a in labels(U)for b in labels(X^U))
        cost+=v
        edges.append((a,b))
        U|=1<<b
    assert cost<=target
    return target-cost,edges

def profile(Q,tags,w):
    subsets=[set()for _ in Q]
    live=[]
    for box,h in tags.items():
        if not all(Q[i]&m for i,m in box):continue
        z=tuple((i,m&Q[i])for i,m in box if Q[i]&~m)
        assert len(z)>=2
        for i,a in z:subsets[i].add(Q[i]^a)
        live.append((z,h))
    fail={}
    trees=[]
    for i,X in enumerate(Q):
        e,row=max_tree(X,subsets[i],w)
        if e:fail[i]=e
        trees.append(row)
    return live,trees,fail

if __name__=='__main__':
    for label,donors in samples(sys.argv[1:]):
        w=Work()
        r=Inspect(donors,w)
        print("summary",label,len(r.S),len(r.demands),Counter(map(len,r.tags)))
        for j in range(2):
            if j:
                if any(len(b)>2 for b in r.tags):break
                Q=fold(r.S,r.cells(w),w)
            else:Q=r.S
            live,trees,fail=profile(Q,r.tags,w)
            print('tree',label,j,prod(x.bit_count()for x in Q),Counter(x.bit_count()for x in Q),len(live),fail)
        print("work",w,flush=True)
