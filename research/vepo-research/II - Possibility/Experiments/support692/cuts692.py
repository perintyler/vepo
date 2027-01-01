from group692 import *
def alt(i):return i+3000*(1 if i>0 else -1)
class Sparse(Engine):
    def __init__(self,a,V,M):
        self.w=Work()
        self.anchor=a.x|{6000+j:j in a.input for j in a.obs}
        self.anchor.update({alt(i):v for i,v in self.anchor.items()})
        B={clean(q) for q in a.B|observation(a)}-{(TRUE,)}
        self.base=B|V|{tuple(map(alt,q)) for q in B}
        assert valid(self.anchor,self.base)
        self.M=M
    def init(self,M):
        self.edges=defaultdict(list)
        self.units=set()
        for r in sorted(self.base|{(-t,alt(t)) for i in M for t in (i,-i)}):
            self.w.charge('index',len(r))
            if len(r)==1:self.units.add(r[0])
            else:
                for t in r:self.edges[-t].append(r)
    def search(self,assumptions):
        w=self.w
        extra=[]
        def skip(q):return False
        def solve(pins,depth):
            if depth>400:raise OverflowError('depth')
            w.charge('states',1,200000)
            fixed=set()
            queue=deque(pins)
            changed=[]
            while queue:
                i=queue.popleft()
                if i in fixed:continue
                if -i in fixed:return
                fixed.add(i)
                if not holds(self.anchor,i):changed.append(i)
                for q in self.edges[i]:
                    w.charge('scan',len(q))
                    if skip(q) or not fixed.isdisjoint(q):continue
                    free=[t for t in q if -t not in fixed]
                    if not free:return
                    if len(free)==1:queue.append(free[0])
            def blocked():
                yield from extra
                for i in changed:
                    for q in self.edges[i]:
                        if not skip(q):yield q
            for q in blocked():
                w.charge('test',len(q))
                if any(t in fixed or (-t not in fixed and holds(self.anchor,t)) for t in q):continue
                for t in q:
                    if -t in fixed:continue
                    solution=solve(sorted(fixed)+[t],depth+1)
                    if solution is not None:return solution
                return
            return self.anchor|{abs(t):t>0 for t in changed}
        return solve(sorted(self.units|set(assumptions)),0)

    def examples(self,a,V,M,bad):
        self.init(M)
        for q in bad:
            self.w.charge('queries',1,2048)
            s=self.search({-alt(i) for i in q})
            if not s:continue
            x={i:s[i] for i in a.x}
            y={i:s[alt(i)] for i in a.x}
            assert valid(x,a.B) and valid(y,a.B)
            u,v=labels(x,a.obs),labels(y,a.obs)
            C=bits(u^v)
            assert C and not M&C and guard(V,u) and not guard(V,v)
            yield frozenset(C),x,y
def greed(a,H,V,M,S,w):
    for b in sorted(S-M):
        if not missing(a,H,V,S-{b},w):S=S-{b}
    return S
def packing(cuts):
    group=[]
    for c in sorted(cuts,key=lambda q:(len(q),sorted(q))):
        if not any(c&d for d in group):group.append(c)
    return group
if __name__=='__main__':
    a,H,V,S=run()
    M=essential()
    w=Work()
    bad=missing(a,H,V,M,w)
    e=Sparse(a,V,M)
    C={c for c,x,y in e.examples(a,V,M,bad)}
    print('cuts',len(C),len(packing(C)),dict(e.w))
    for c in sorted(C,key=sorted):print('hit',sorted(i-6000 for i in c))
    S=greed(a,H,V,M,S,w)
    print('extra',len(S),sorted(i-6000 for i in S-M),dict(w))
