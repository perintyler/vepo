from check691 import *
def cnf():
    a,H,out=region()
    least,keep=trim(a,H,Work())
    lists=compile_all(a,H,keep)
    return a,check(a,H,keep,lists)
def bits(o):return {i+6000 for i in o}
def guard(V,o):
    z=bits(o)
    return all(any((abs(t) in z)==(t>0) for t in q) for q in V)
class Engine:
    def __init__(self,a,V):
        self.w=Work()
        self.anchor=a.x|{side(i):v for i,v in a.x.items()}|{6000+j:j in a.input for j in a.obs}
        B={clean(q) for q in a.B}-{(TRUE,)}
        O=observation(a)
        base=B|V|O|{tuple(map(side,q)) for q in B|O}
        assert valid(self.anchor,base)
        self.edges=defaultdict(list)
        self.units=set()
        for r in sorted(base):
            self.w.charge('index',len(r),2000000)
            if len(r)==1:self.units.add(r[0])
            else:
                for t in r:self.edges[-t].append(r)
    def find(self,a,j,assumptions):
        b=6000+j
        w=self.w
        r=tuple(map(side,a.obs[j]))
        extra={clean((b,i)) for i in r}|{clean((-b,*(-t for t in r)))}
        extra=sorted(extra-{(TRUE,)})
        assert all(abs(t)<6000 or abs(t)==b for q in extra for t in q)
        def skip(q):return (b in q or -b in q) and any(3000<abs(i)<6000 for i in q)
        # Negative side uses reversed b. Its definition must contain a physical literal.
        if not scope(r):return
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
def find(a,V):
    e=Engine(a,V)
    supp=sorted({abs(t) for q in V for t in q})
    have={}
    for b in supp:
        j=b-6000
        for q in sorted(V,key=lambda q:(len(q),q)):
            if b not in q and -b not in q:continue
            e.w.charge('queries',1,2048)
            x=e.find(a,j,[t if abs(t)==b else -t for t in q])
            if x is None:continue
            u={i:x[i] for i in a.x}
            v={i:x[side(i)] for i in a.x}
            e.w.charge('audit',2*(sum(map(len,a.B))+2*len(a.obs)+sum(map(len,V))))
            assert valid(u,a.B) and valid(v,a.B)
            s,t=labels(u,a.obs),labels(v,a.obs)
            assert s^t=={j} and guard(V,s) and not guard(V,t)
            have[b]=[sorted(i for i in a.x if y[i]!=a.x[i]) for y in [u,v]]
            break
    print('mandatory',len(have),sorted(b-6000 for b in set(supp)-have.keys()),dict(e.w))
    for b in sorted(have):print('pair',b-6000,*have[b])
if __name__=='__main__':find(*cnf())
