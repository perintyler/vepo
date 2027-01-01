from indexer import *
from compiled import routes,CONTROLS
from functools import lru_cache
class Router(Dictionary):
    def __init__(self,tag):
        super().__init__(tag)
        self.stats=Counter()
        n,extra,self.plans,self.exc,self.plan=routes(self.d,self.ids,self.g,self.m,self.forms,tag=='021',self.stats)
        assert n+extra==self.size
        if self.cells:
            h=clamp(self.d,self.g,FIXED|digit(133),ONES|digit(133))
            self.K,_=self.d.reveals(self.ids[B_NAMES[0]],h,self.m)
        assert len(self.plans)<1000000
    def route(self,i,x):
        d=self.d
        def primary(y):return self.primary.rank(y&mask(d,self.A,y))
        def regular(y,p):
            force,steps=p
            if force:y|=digit(79)
            need=y^self.fill(y,mask(d,self.A,y))
            correction=0
            for bit,u,v in steps:
                if ((need&v).bit_count()+(correction&u).bit_count())%2:correction|=bit
            return primary(y^correction)
        for attempt in range(2):
            k=sum(1<<j for j,t in enumerate(CONTROLS) if digit(t)&x) if self.cells else 0
            p=self.plans.get((i,k),())
            if p==():
                return primary(x),'direct'
            if p is not None:
                return regular(x,p),'normalize' if p[0] else 'full'
            missing=sum(j for j,v in self.exc[i].items() if ev(d,v,x))
            assert not missing&~M
            if missing!=M:return regular(x,self.plan(missing,F)),'subset'
            need=x^self.fill(x,mask(d,self.A,x))
            if not (need&M).bit_count()%2:
                return regular(x,self.plan(M^digit(121),F)),'parity'
            assert x&FIXED==ONES and x&digit(133) and not attempt
            J=mask(d,self.J,x)
            diff=J&~mask(d,self.K,x)
            if diff:
                self.stats['flip']+=1
                x^=diff&-diff
                continue
            addr=self.primary.total+2*self.cells.rank(J&x)+int(bool(x&digit(104)))
            return addr,'extra'
        raise AssertionError
def actual(t,x,w):
    rev=[[] for _ in t.g]
    for i,edges in enumerate(t.g):
        w['visits']+=len(edges)
        assert w['visits']+t.d.visits<8000000
        for j,v in edges:
            if not v or bool(x&digit(abs(v)))==(v>0):rev[j].append(i)
    y=t.m.copy()
    q=deque(range(len(y)))
    while q:
        j=q.popleft()
        w['visits']+=len(rev[j])
        assert w['visits']+t.d.visits<8000000
        for i in rev[j]:
            if y[j]&~y[i]:
                y[i]|=y[j]
                q.append(i)
    return y
def inputs(t,rng):
    U=(1<<t.d.n)-1
    yield 0
    yield U
    for _ in range(8):yield rng.getrandbits(t.d.n)
    if t.cells:
        for _ in range(5):
            k=rng.randrange(t.size-t.primary.total)
            yield t.anchor(t.primary.total+k)
        for _ in range(8):
            x=(rng.getrandbits(t.d.n)&~FIXED)|ONES|digit(133)
            parity=(t.fill(x,mask(t.d,t.A,x))&M).bit_count()%2
            if (x&M).bit_count()%2==parity:x^=digit(121)
            yield x
            yield x^digit(121)
if __name__=='__main__':
    rng=Random(10201)
    for tag in ['021','402','513','604','615']:
        t=Router(tag)
        w=Counter()
        hist=Counter()
        sizes=[]
        for x in inputs(t,rng):
            expected=actual(t,x,w)
            seen={}
            for i,mask0 in enumerate(expected):
                j,case=t.route(i,x)
                hist[case]+=1
                if j not in seen:seen[j]=t.anchor(j)
                assert not (x^seen[j])&mask0,(tag,i,j,case)
            sizes.append(len(seen))
        print(tag,t.size,len(t.plans),len(set(t.plans.values())),t.d.visits,w,t.stats,hist,sizes,flush=True)
