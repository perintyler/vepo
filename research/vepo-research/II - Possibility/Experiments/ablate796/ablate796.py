from effect_spectrum import *
from scope719 import cases
from shape764 import get
import json
from factor793 import *
from spectrum_circuit import Circuit,Edge as CountEdge
from heapq import heapify,heappush,heappop
from types import SimpleNamespace

policy=sys.argv[1]
assert policy in ('plain','large')
weight=-1 if policy=='large' else 1

class Group(Factor):
    def __init__(self,z):
        self.names=sorted(z.visible)
        assert len(self.names)<=8192
        self.work=w=Budget()
        bits={v:1<<j for j,v in enumerate(self.names)}
        old=z.circuit
        self.nodes=[None]
        c=Circuit(w)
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
        rebuilt=c.finish(CountEdge(root.gate,root.shift,0))
        self.index=SimpleNamespace(circuit=c,signs=z.signs,on=z.on,counts=rebuilt,visible=z.visible)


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
            self.result=Group(self)
            self.counts=self.result.index.counts
            del self.circuit
        except Infeasible:
            self.circuit = None


def case(name,args,fresh):
    delay=8 if name in ['double','greedy',((16,0),5)] else 2
    lo,c=get(name)
    target={lo+i:n for i,n in enumerate(c) if n}
    d=max(target,key=target.get)
    log=dict(name=name,d=d,delay=delay)
    w=Budget()
    try:
        index=(Direct if fresh else EffectSpectrum)(*args,delay=delay)
        assert index.counts==target
        log['compiler']=index.work
        m=len(args[-1])
        if fresh:
            log['arithmetic']=index.result.work
            counts=index.result.gradient(d,m,w)[0]
        else:counts=votes(index,d,m,w)[0]
        assert len(counts)==m and all(0<=v<=target[d] for v in counts)
        log['counts']=counts
    except OverflowError as e:log['unknown']=str(e)
    log['reverse']=w
    print(json.dumps(log,sort_keys=True))
if __name__=='__main__':
    for name,args in cases():
        gc.collect()
        case(name,args,True)
