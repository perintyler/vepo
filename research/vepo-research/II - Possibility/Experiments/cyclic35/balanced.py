from dataclasses import dataclass
from floors import _bits
from heapq import heapify, heappop, heappush

@dataclass(frozen=True,slots=True)
class Law:
    best: int = 0
    groups: tuple = ()
    losses: tuple = ()
    low: int = 0
    high: int = 0

    def combine(self, other):
        groups = list(self.groups)
        for mask, gain in other.groups:
            keep = []
            for m, g in groups:
                if m & mask:
                    mask |= m
                    gain += g
                else:
                    keep.append((m, g))
            groups = keep + [(mask, gain)]
        return Law(self.best+other.best, tuple(sorted(groups)), tuple(sorted(self.losses+other.losses)),
                   self.low|other.low, self.high|other.high)

    def forget(self, bit):
        keep = []
        s, w = self.best, self.losses
        for m, g in self.groups:
            if m == bit:
                s += max(g, 0)
                w = tuple(sorted(w+(abs(g),)))
            else:
                keep.append((m & ~bit, g))
        return Law(s, tuple(sorted(keep)), w, self.low, self.high)

@dataclass
class Budget:
    bags: int = 0
    joins: int = 0
    saved: int = 0
    weights: int = 0
    tests: int = 0
    scans: int = 0
    peak: int = 0

    def step(self, name, limit, n=1):
        x = getattr(self, name)+n
        if x > limit: raise OverflowError(name)
        setattr(self,name,x)

    def dominates(self, a, b):
        self.step('tests',4000000)
        d=a.best-b.best
        if d<0: return False
        self.step('scans',30000000,len(a.groups)+len(a.losses))
        for (_,x),(_,y) in zip(a.groups,b.groups,strict=True):
            d-=max(0,y-x)
        if d<0: return False
        for x,y in zip(a.losses,b.losses,strict=True):
            if x>y:
                d-=x-y
                if d<0: return False
        return True

    def add(self, table, law):
        key=tuple(m for m,_ in law.groups),len(law.losses)
        row=table.setdefault(key,[])
        if any(self.dominates(x,law) for x in row): return
        self.step('saved',250000)
        self.step('weights',8000000,len(law.groups)+len(law.losses))
        new=[x for x in row if not self.dominates(law,x)]
        new.append(law)
        table[key]=new
        self.peak=max(self.peak,len(new))

    def cross(self, left, right):
        out={}
        for x in left:
            for y in right:
                self.step('joins',2000000)
                self.add(out,x.combine(y))
        return flatten(out)

def flatten(table):
    return [x for row in table.values() for x in row]

def subsets(x):
    y=x
    while True:
        yield y
        if not y: break
        y=(y-1)&x

def reduce_graph(g,part,arcs,steps,b):
    m=len(part)
    seq={v:i for i,(v,_) in enumerate(steps)}
    up=[0]*m
    down=[0]*m
    for i,j in arcs:
        up[i]|=1<<j
        down[j]|=1<<i
    pending=[[] for _ in range(m)]
    roots=[]
    islands=[]
    for v,rest in steps:
        bit=1<<v
        bag=bit|rest
        score=sum(g[i] for i in _bits(part[v]))
        if not up[v]|down[v]:
            islands.append((abs(score),part[v],score))
            continue
        table={}
        children=sorted(pending[v],key=lambda x:sum(map(len,x[1].values())))
        for hi in subsets(bag):
            for lo in subsets(hi):
                b.step('bags',3000000)
                if any((mask&bit and up[v]&rest&~mask) or
                       (not mask&bit and down[v]&rest&mask) for mask in (hi,lo)):
                    continue
                free=hi^lo
                block=((((up[v]|down[v])&rest)|bit)&free,score)
                init=Law(score if lo&bit else 0,(block,) if free&bit else (),(),
                         part[v] if lo&bit else 0,part[v] if hi&bit else 0)
                queue=[(1,0,[init])]
                for j,(sep,child) in enumerate(children,1):
                    items=child.get((hi&sep,lo&sep),())
                    if not items:
                        queue=[]
                        break
                    queue.append((len(items),j,items))
                if not queue: continue
                heapify(queue)
                ticket=len(queue)
                while len(queue)>1:
                    items=b.cross(heappop(queue)[2],heappop(queue)[2])
                    heappush(queue,(len(items),ticket,items))
                    ticket+=1
                entries=queue[0][2]
                if entries:
                    row=table.setdefault((hi&rest,lo&rest),{})
                    for x in entries: b.add(row,x.forget(bit))
        if len(children)>=12: print('bucket',v,len(children),sum(len(r) for d in table.values() for r in d.values()),b)
        pending[v]=[]
        if rest:
            parent=min(_bits(rest),key=seq.get)
            pending[parent].append((rest,{k:flatten(x) for k,x in table.items()}))
        else:
            roots.append(flatten(table[0,0]))
    heap=[(len(x),i,x) for i,x in enumerate(roots or [[Law()]])]
    heapify(heap)
    serial=len(heap)
    while len(heap)>1:
        x=heappop(heap)[2]
        y=heappop(heap)[2]
        out=b.cross(x,y)
        heappush(heap,(len(out),serial,out))
        serial+=1
    return heap[0][2],sorted(islands)
