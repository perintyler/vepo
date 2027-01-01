"""Guard comparison over immutable binary batches, no parser assumptions."""
from pathlib import Path
import sys,json,random
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'focus25'))
import focus
from atlas import accepts,random_tree,oracle_for,selector,crossed,parse
class NotTree(Exception):pass

class Family:
    def __init__(self,w):
        self.w=w;self.lists={};self.count=defaultdict(dict);self.rows={}
    def edit(self,i,b,k,add):
        self.w['edits']+=1
        pair=self.lists.setdefault(i,({},{}))
        if pair[0] and pair[1]:del self.count[len(pair[0])+len(pair[1])][i]
        if add:pair[b][k]=None
        else:del pair[b][k]
        if pair[0] and pair[1]:self.count[len(pair[0])+len(pair[1])][i]=None
        if not pair[0] and not pair[1]:del self.lists[i]
    def add(self,k,row):
        self.rows[k]=row
        for i,b in row.items():self.edit(i,b,k,True)
    def make(self):
        size=len(self.rows)
        if size==1:
            key,row=self.rows.popitem()
            self.w['leaves']+=1
            return (None,key,tuple(row.items()))
        full=self.count[size]
        if not full:raise NotTree
        pivot=next(reversed(full))
        sides=self.lists[pivot]
        small=int(len(sides[1])<len(sides[0]))
        group=list(sides[small])
        for k in list(sides[0])+list(sides[1]):
            b=self.rows[k].pop(pivot)
            self.edit(pivot,b,k,False)
        minority=Family(self.w)
        for k in group:
            row=self.rows.pop(k)
            self.w['moved']+=len(row)
            for i,b in row.items():self.edit(i,b,k,False)
            minority.add(k,row)
        self.w['splits']+=1
        a=minority.make();b=self.make()
        return (pivot,b,a) if small else (pivot,a,b)
class Forest:
    def __init__(self,w):
        self.w=w;self.batches={}
    def add(self,cube):
        cells=[cube]
        while len(cells) in self.batches:
            cells.extend(self.batches.pop(len(cells))[0])
        builder=Family(self.w)
        for k,c in enumerate(cells):
            builder.add(k,dict(c));self.w['init_literals']+=len(c)
        try:t=builder.make()
        except NotTree:t=None;self.w['non_tree']+=1
        self.w['builds']+=1
        self.batches[len(cells)]=cells,t
    def lookup(self,bits):
        self.w['queries_guard']+=1
        def fits(row):
            for j,b in row:
                self.w['residual']+=1
                if bits[j]!=b:return False
            return True
        for cells,t in self.batches.values():
            self.w['batches']+=1
            if t is None:
                for cube in cells:
                    self.w['scan']+=1
                    if fits(cube):return cube
                continue
            while t[0] is not None:
                self.w['splits_used']+=1
                t=t[1+bits[t[0]]]
            if fits(t[2]):return cells[t[1]]
        return None

class Compiled:
    """Compatible with focus.search. Share a forest across all candidates."""
    def __init__(self,n,posts,w):
        self.bits=[0]*n;self.w=w
        if Compiled.live is None:
            Compiled.live=Forest(w);self.owner=True
        else:self.owner=False
        self.forest=Compiled.live
        self.prev=None
    def setbit(self,i,b):
        self.w['flip_checks']+=1;self.bits[i]=b
    @property
    def blocked(self):return self.forest.lookup(self.bits) is not None
    def candidate(self):return sum(b<<i for i,b in enumerate(self.bits))
    def install(self,c):
        if self.owner:self.forest.add(c)
def run():
    seed=261219;rng=random.Random(seed);summary=Counter()
    def check(parts,n,tree,tag=None):
        w=Counter()
        index=Forest(w);prior=[]
        keys=list(parts);rng.shuffle(keys)
        for cell in keys:
            index.add(cell);prior.append(cell)
            for x in (range(1<<n) if n<=7 and not tag else [rng.getrandbits(n)]):
                bits=[(x>>j)&1 for j in range(n)]
                assert index.lookup(bits)==next((c for c in prior if accepts(c,x)),None)
        if tree:assert w['non_tree']==0
        if not tag:
            summary.update(w)
            summary['instances']+=1;summary['cells']+=len(parts)
            return
        oracle=oracle_for(parts)
        for t in (0,3):
            before=[];after=[]
            def logged(x):
                before.append(x);return oracle(x)
            def again(x):
                after.append(x);return oracle(x)
            ref,base=focus.search(n,logged,251219+n,t)
            old=focus.Guard;Compiled.live=None
            try:
                focus.Guard=Compiled
                outcome,fast=focus.search(n,again,251219+n,t)
            finally:focus.Guard=old
            assert before==after and outcome==ref==parts
            if tree:assert not fast['non_tree']
            print(json.dumps([tag,n,len(parts),t,{k:base[k] for k in ['guard_init','updates','incidence','conditional']},fast]))
    for _ in range(480):
        n=rng.randint(1,7)
        check(random_tree(rng,n,n),n,True)
    for _ in range(120):
        n=rng.randint(3,7)
        order=rng.sample(range(n),3)
        check({tuple((order[i],b) for i,b in c):l for c,l in crossed(1).items()},n,False)
    print(json.dumps(summary))
    witness=[parse(s) for s in ('00*','*10','1*1','011','100')]
    test=Family(Counter())
    for i,c in enumerate(witness):test.add(i,dict(c))
    try:test.make()
    except NotTree:pass
    else:assert False
    for n in [12,80,256]:
        check(focus.hidden(range(n),[0]*n),n,True,'zero-tail')
    check(focus.opposed(80),80,True,'opposed')
    check(focus.parallel(40,3),40,True,'selector-last')
    check(crossed(3),9,False,'crossed')
    check({tuple(sorted(c)):v for c,v in selector(6).items()},70,True,'selector')
    for n in [2,6,8]:
        check({tuple((j,(i>>j)&1) for j in range(n)):i for i in range(1<<n)},n,True,'points')
if __name__=='__main__':run()

