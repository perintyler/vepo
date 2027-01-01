from factored_spectrum import *
from nearest_reduce import Propagation
from all837 import solve
from factored_query import bounded
from collections import Counter,defaultdict

def plan(raw,w):
    rows,payments,flags=raw
    R,V,fixed,expand=reduce_formula(rows,set(flags),w)
    allids=set(map(abs,expand.values()))
    degree=Counter(abs(t) for r in R for t in r)
    g=Propagation(R,w)
    def residual(seed):
        pins=g.propagate(seed)
        if pins is None:return (0,0,0)
        parent={i:i for i in allids-set(map(abs,pins))}
        w.charge('scan',len(parent)+sum(map(len,R)))
        def root(i):
            while parent[i]!=i:
                parent[i]=parent[parent[i]]
                i=parent[i]
            return i
        for r in R:
            if r&pins:continue
            free=[abs(t) for t in r if -t not in pins]
            a=root(free[0])
            for j in free[1:]:parent[root(j)]=a
        sizes=Counter(root(i) for i in parent)
        return sum(v*v for v in sizes.values()),max(sizes.values(),default=0),len(parent)
    trials=[]
    for i in sorted(V,key=lambda i:(-degree[i],i))[:40]:
        scores=[residual([t]) for t in [i,-i]]
        j=min(k for k in flags if abs(expand.get(k,0))==i)
        trials.append((max(s[0] for s in scores),sum(s[0] for s in scores),i,j,flags[j],scores))
    trials.sort()
    return (trials[0][3] if trials else None),dict(start=residual([]),top=trials[:5])

class Branch(FactoredSpectrum):
    def __init__(self,raw,pins,size,work,arithmetic,delay=2):
        self.work=work
        self.arithmetic=arithmetic
        self.size=size
        self.counts={}
        rows,payments,flags=raw
        rows=rows|{frozenset([i]) for i in pins}
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            if len(visible) > 8192:
                raise OverflowError("visible mask")
            self.names = sorted(visible)
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            recipe = Recipe(self.work)
            root = Histograms(seq, recipe, self.work).compile(seq, simple, visible, cost, len(payments & fixed))
        except Infeasible:
            return
        self.nodes = [None]
        self.circuit = Coefficients(self.arithmetic)
        self.root = Builder(self).factor(recipe, root)
        self.counts = self.circuit.finish(Edge(self.root.gate, self.root.shift, 0))


def combine(both,w):
    counts=Counter()
    pool=defaultdict(Counter)
    for hist,front in both:
        for d,n in hist.items():counts[d]=bounded(counts[d]+n)
        for d,items in front.items():
            w.charge('union',len(items))
            for k,b,n in items:pool[d][k,b]=bounded(pool[d][k,b]+n)
    out={}
    for d,row in pool.items():
        table=out[d]=[]
        for k,b in sorted(row):
            if not table or b<table[-1][1]:table.append((k,b,row[k,b]))
    assert counts.keys()==out.keys()
    return dict(counts),out

def run(args,out):
    w=out['plan']=Budget()
    try:
        raw=formula(*args,w)
        sel,out['rank']=plan(raw,w)
    except Infeasible:return {},{}
    c=out['compile']=Budget()
    a=out['arith']=Budget()
    s=out['work']=Budget()
    both=[]
    out['branches']=[]
    for pins in ([[-sel],[sel]] if sel else [[]]):
        z=Branch(raw,pins,len(args[-1]),c,a)
        if not z.counts:continue
        out['branches'].append([pins,len(z.nodes),len(z.counts),sum(z.counts.values())])
        f=solve(z,[b for p,t,b in args[-1]],s)
        both.append((z.counts,f))
        del z
    return combine(both,w)
