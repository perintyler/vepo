from effect_spectrum import *
from scope719 import cases
from shape764 import get
import json
from factor793 import *
from spectrum_circuit import Circuit,Edge as CountEdge
from heapq import heapify,heappush,heappop
from types import SimpleNamespace

class Group(Factor):
    def __init__(self,z,policy):
        weight=-1 if policy=='large' else 1
        self.names=sorted(z.visible)
        assert len(self.names)<=8192
        self.work=w=Budget()
        bits={v:1<<j for j,v in enumerate(self.names)}
        old=z.circuit
        self.nodes=[None]
        c=Circuit(w)
        self.products=[]
        pool={}
        span=[0]
        gates=[0]
        def intern(op,a,b):
            if b<a:a,b=b,a
            key=op,a,b
            if key not in pool:
                w.charge('nodes',1,200000)
                pool[key]=len(self.nodes)
                self.nodes.append(key)
                gate=c._gate(op=='mul',(a.gate,a.shift),(b.gate,b.shift))
                gates.append(gate)
                if op=='add':span.append(max(span[a.proof]+a.shift,span[b.proof]+b.shift))
                else:span.append(span[a.proof]+span[b.proof])
            else:w.charge('reuse',1)
            return pool[key]
        def edge(ids,shift,m):
            if not ids:return Edge(0,0,shift,m)
            if len(ids)>1:self.products.append([(gates[i],span[i]) for i in ids])
            heap=[(weight*span[i],i) for i in ids]
            heapify(heap)
            while len(heap)>1:
                w.charge('join',len(heap).bit_length())
                _,i=heappop(heap)
                _,j=heappop(heap)
                p=intern('mul',Edge(gates[i],i,0,0),Edge(gates[j],j,0,0))
                heappush(heap,(weight*span[p],p))
            p=heap[0][1]
            return Edge(gates[p],p,shift,m)
        done={0:((),0)}
        for p in old.live:
            w.charge('live',1)
            op,x,y,base=old.proofs[p]
            a,m=done[x.proof]
            if op=='lit':
                done[p]=a,m|bits.get(y,0)
                continue
            b,n=done[y.proof]
            w.charge('terms',len(a)+len(b))
            if op=='mul':
                assert not m&n
                done[p]=a+b,m|n
            else:
                l,r=Counter(a),Counter(b)
                shared=l&r if policy!='plain' else Counter()
                w.charge('extracted',sum(shared.values()))
                mask=m&n
                left=edge(list((l-shared).elements()),x.shift-base,m^mask)
                right=edge(list((r-shared).elements()),y.shift-base,n^mask)
                ident=intern('add',left,right)
                done[p]=tuple(shared.elements())+(ident,),mask
        ids,m=done[old.root.proof]
        self.root=root=edge(ids,old.root.shift,m)
        self.index=SimpleNamespace(circuit=c,signs=z.signs,on=z.on,visible=z.visible)
class Proof(Circuit):
    def _gate(self,product,a,b):
        return 0
    def finish(self,root):
        self.root=root
        seen = set()
        stack = [root.proof]
        while stack:
            p = stack.pop()
            if p and p not in seen:
                seen.add(p)
                op, a, b, _ = self.proofs[p]
                stack.append(a.proof)
                if op != "lit":
                    stack.append(b.proof)
        self.live = sorted(seen)
        self.work["liveproof"] = len(seen)

class Direct:
    def __init__(self, model, base, final, callers, chunks, delay=2):
        require(type(delay) is int and 0 <= delay <= 16000)
        self.work = Budget()
        self.counts = {}
        rows, payments, flags = formula(model, base, final, callers, chunks, self.work)
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            self.visible = visible
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            self.circuit = Proof(self.work)
            builder = Histograms(seq, self.circuit, self.work)
            root = builder.compile(seq, simple, visible, cost, len(payments & fixed))
            del builder
            self.circuit.finish(root)
        except Infeasible:
            self.circuit = None



def runs(bits,w):
    while bits:
        w.charge('runs',1)
        start=(bits&-bits).bit_length()-1
        u=bits>>start
        n=(u^(u+1)).bit_length()-1
        yield start,start+n-1
        bits-=((1<<n)-1)<<start

def full(n):
    return (1<<n)-1

def spread(bits,n,w):
    ans=0
    for i,j in runs(bits,w):ans|=full(j-i+1+n)<<i
    return ans

def convolve(a,b,w):
    if b.bit_count()>a.bit_count():a,b=b,a
    ans=0
    for i,j in runs(b,w):ans|=spread(a,j-i,w)<<i
    return ans

def prefix(t,m,n):
    def triangle(x):return (x+1)*(x+2)//2 if x>=0 else 0
    return triangle(t)-triangle(t-m)-triangle(t-n)+triangle(t-m-n)

def forecast(f,d):
    w=Budget()
    c=f.index.circuit
    seen=set()
    stack=[f.root.gate]
    while stack:
        p=stack.pop()
        if p and p not in seen:
            seen.add(p)
            stack.extend(i for i,j in c.gates[p][1:])
    masks={0:1}
    for p in sorted(seen):
        w.charge("live",1)
        product,(x,i),(y,j)=c.gates[p]
        a,b=masks[x],masks[y]
        if product:
            assert not i and not j
            w.charge('pairs',a.bit_length()*b.bit_length())
            out=convolve(a,b,w)
        else:out=(a<<i)|(b<<j)
        assert out.bit_length()<=8193 and out&1
        w.charge('coeff',out.bit_length(),2000000)
        masks[p]=out
    root=f.root
    degree=d-root.shift
    assert degree>=0 and (masks[root.gate]>>degree)&1
    need=defaultdict(int)
    need[root.proof]=1<<degree
    for p in range(len(f.nodes)-1,0,-1):
        if not need[p]:continue
        w.charge('live',1)
        want=need[p]
        w.charge('states',want.bit_count(),2000000)
        op,x,y=f.nodes[p]
        a,b=masks[x.gate],masks[y.gate]
        if op=='add':
            for e in (x,y):
                need[e.proof]|=(want>>e.shift)&masks[e.gate]
        else:
            assert not x.shift and not y.shift
            m,n=a.bit_length(),b.bit_length()
            for i,j in runs(want,w):
                w.charge('splits',prefix(j,m,n)-prefix(i-1,m,n))
            for e,peer in [(x,b),(y,a)]:
                possible=0
                for i,j in runs(peer,w):
                    possible|=spread(want,j-i,w)>>j
                need[e.proof]|=possible&masks[e.gate]
    return [w['pairs'],w['splits'],w['states'],w['coeff']],dict(w)

policies=['small','plain','large']
from trees798 import tri
from math import prod
def value(spans,order):
    W=sum(spans)
    d=W//2
    heap=[order*i for i in spans]
    heapify(heap)
    forward=reverse=0
    while len(heap)>1:
        a=order*heappop(heap)
        b=order*heappop(heap)
        u=(a+1)*(b+1)
        forward+=u
        reverse+=u-sum(tri(a+b-r-1)-tri(a-r-2)-tri(b-r-2) for r in (d,W-d))
        heappush(heap,order*(a+b))
    return forward,reverse
def check(key,args):
    z=Direct(*args,delay=8 if key in ('double','greedy',((16,0),5)) else 2)
    f=Group(z,'small')
    c=f.index.circuit
    w=Budget()
    masks=[1]
    for mul,(a,i),(b,j) in c.gates[1:]:
        w.charge('live',1)
        if mul:r=convolve(masks[a],masks[b],w)
        else:r=(masks[a]<<i)|(masks[b]<<j)
        assert r.bit_length()<=8193
        masks.append(r)
    groups=[]
    for group in f.products:
        w.charge("positions",len(group))
        if all(masks[g]==full(s+1) for g,s in group):
            groups.append(sorted(s for g,s in group))
    if not groups:
        print('none',key)
        return
    seq=max(groups,key=lambda x:(len(x),sum(x),x))
    n=len(seq)
    t=1
    for i in range(1,2*n-2,2):
        if t>((1<<8192)-1)//i:
            t=None
            break
        t*=i
    best=value(seq,1)
    other=value(seq,-1)
    assert sum(best)<=sum(other)
    print('group',key,len(groups),len(f.products),n,sum(seq),best,other,len(str(t)) if t else None,dict(w))
    print('data',key,seq,t)
if __name__=='__main__':
    for key,args in cases():
        gc.collect()
        check(key,args)
