from effect_spectrum import *
from scope719 import cases
from shape764 import get
import json
from factor793 import *
from spectrum_circuit import Circuit,Edge as CountEdge
from heapq import heapify,heappush,heappop
from types import SimpleNamespace

from math import comb
class Powers(Circuit):
    def __init__(self,w):
        super().__init__(w)
        self.block={}
        self.id={}
    def power(self,k,s):
        key=k,s
        if key not in self.id:
            self.work.charge('gates',1,160000)
            number=len(self.gates)
            self.gates.append((True,(0,0),(0,0)))
            self.block[number]=key
            self.id[key]=number
        return self.id[key]
    def _evaluate(self,g):
        if g not in self.block:return super()._evaluate(g)
        k,s=self.block[g]
        if k>=8192:raise OverflowError("power")
        self.work.charge("choose",k+1)
        a=self._allocate(k*s+1)
        if not s:a[0]=1<<k
        else:
            a[0]=1
            for j in range(1,k+1):a[j*s]=a[(j-1)*s]*(k+1-j)//j
        return a

class Group(Factor):
    def __init__(self,z):
        self.names=sorted(z.visible)
        assert len(self.names)<=8192
        self.work=w=Budget()
        bits={v:1<<j for j,v in enumerate(self.names)}
        old=z.circuit
        self.nodes=[None]
        c=Powers(w)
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
        def compress(ids):
            groups=defaultdict(list)
            rest=[]
            w.charge('classify',len(ids))
            for p in ids:
                op,a,b=self.nodes[p]
                if op=='add' and not a.proof and not b.proof:
                    assert a.shift==0
                    groups[b.shift].append(p)
                else:rest.append(p)
            for step,items in sorted(groups.items()):
                if len(items)<2:
                    rest+=items
                    continue
                k=len(items)
                key=('power',tuple(sorted((self.nodes[p][1].bits,self.nodes[p][2].bits) for p in items)),step)
                if key not in pool:
                    w.charge('nodes',1,200000)
                    w.charge('power',1)
                    w.charge('grouped',k)
                    pool[key]=len(self.nodes)
                    self.nodes.append(key)
                    span.append(step*k)
                    gates.append(c.power(k,step))
                rest.append(pool[key])
            return rest
        def edge(ids,shift,m):
            ids=compress(ids)
            if not ids:return Edge(0,0,shift,m)
            heap=[(span[i],i) for i in ids]
            heapify(heap)
            while len(heap)>1:
                w.charge('join',len(heap).bit_length())
                _,i=heappop(heap)
                _,j=heappop(heap)
                p=intern('mul',Edge(gates[i],i,0,0),Edge(gates[j],j,0,0))
                heappush(heap,(span[p],p))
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
                shared=l&r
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


    def gradient(self,d,m,w):
        z=self.index
        c=z.circuit
        n=z.counts[d]
        pending=defaultdict(dict)
        needed={}
        offsets=Counter()
        def push(e,i,t):
            if e.bits:
                w.charge("edge",1)
                offsets[e.bits]+=t*c._weight(e,i)
            if e.proof:
                w.charge('updates',1)
                row=pending[e.proof]
                k=i-e.shift
                if k not in row:w.charge('outside',1,2000000)
                row[k]=bounded(row.get(k,0)+t)
        push(self.root,d,1)
        for p in range(len(self.nodes)-1,0,-1):
            if p not in pending:continue
            w.charge('live',1)
            op,x,y=self.nodes[p]
            layer=pending.pop(p)
            needed[p]=tuple(layer)
            if op=='power':
                step=y
                k=len(x)
                high=low=0
                w.charge('power_terms',len(layer))
                if step==0:
                    high=low=bounded(layer[0]<<(k-1))
                else:
                    for j,t in layer.items():
                        assert j%step==0
                        q=j//step
                        weight=comb(k,q)
                        low+=t*(weight*(k-q)//k)
                        high+=t*(weight*q//k)
                w.charge('broadcast',k)
                for a,b in x:
                    offsets[a]+=low
                    offsets[b]+=high
                continue
            for j,t in layer.items():
                if op=='add':
                    for e in (x,y):
                        if c._weight(e,j):push(e,j,t)
                else:
                    for k,count,u in c._blocks(x,y,j,w):
                        push(x,k,t*u)
                        push(y,j-k,t*(count//u))
        assert not pending
        freq=Counter()
        for mask,t in offsets.items():
            w.charge('fan',mask.bit_count())
            while mask:
                k=mask&-mask
                freq[self.names[k.bit_length()-1]]+=t
                mask-=k
        for i in self.names:
            assert 0<=freq[i]<=n
            freq[-i]=n-freq[i]
        return tuple(n if k in z.on else freq[z.signs.get(k,0)] for k in range(m)),needed

    def optimize(self,d,needed,weights,w):
        z=self.index
        c=z.circuit
        constant=sum(weights[j] for j in z.on)
        slope=Counter()
        for j,t in z.signs.items():
            if t>0:slope[t]+=weights[j]
            else:
                constant+=weights[j]
                slope[-t]-=weights[j]
        def cost(mask):
            w.charge('labels',mask.bit_count())
            v=0
            while mask:
                k=mask&-mask
                v+=slope[self.names[k.bit_length()-1]]
                mask-=k
            return v
        fan=Counter(e.proof for p in needed if self.nodes[p][0]!='power' for e in self.nodes[p][1:])
        tables={0:{0:0}}
        for p in sorted(needed):
            w.charge('live',1)
            op,x,y=self.nodes[p]
            row=tables[p]={}
            w.charge('states',len(needed[p]),2000000)
            if op=='power':
                w.charge('prices',len(x)*len(x).bit_length())
                base=0
                delta=[]
                for a,b in x:
                    u=cost(a)
                    base+=u
                    delta.append(cost(b)-u)
                if y:
                    prefix=[base]
                    for v in sorted(delta):prefix.append(prefix[-1]+v)
                    for j in needed[p]:
                        assert j%y==0
                        row[j]=prefix[j//y]
                else:row[0]=base+sum(min(0,v) for v in delta)
                continue
            if op=='add':
                edges=[(e,cost(e.bits)) for e in (x,y)]
                for j in needed[p]:
                    row[j]=min(tables[e.proof][j-e.shift]+v for e,v in edges if j-e.shift in tables.get(e.proof,{}))
            else:
                a,b=tables[x.proof],tables[y.proof]
                assert not x.bits and not y.bits and x.shift==y.shift==0
                for j in needed[p]:
                    row[j]=min(a[k]+b[j-k] for k,_,_ in c._blocks(x,y,j,w))
            for e in (x,y):
                fan[e.proof]-=1
                if e.proof and not fan[e.proof]:tables.pop(e.proof,None)
        return bounded(constant+cost(self.root.bits)+tables[self.root.proof][d-self.root.shift])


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
            counts,needed=index.result.gradient(d,m,w)
            if name in ('double','greedy'):
                opt=Budget()
                weights=[i%13-6 for i in range(m)]
                log['minimum']=index.result.optimize(d,needed,weights,opt)
                log['opt']=opt
        else:counts=votes(index,d,m,w)[0]
        assert len(counts)==m and all(0<=v<=target[d] for v in counts)
        log['counts']=counts
    except OverflowError as e:log['unknown']=str(e)
    log['reverse']=w
    print(json.dumps(log,sort_keys=True))
if __name__=='__main__':
    for name,args in cases():
        gc.collect()
        case(name,args,sys.argv[1]=='new')
