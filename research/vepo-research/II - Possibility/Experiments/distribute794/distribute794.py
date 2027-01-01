from factor793 import *
from spectrum_circuit import Circuit,Edge as CountEdge
from heapq import heapify,heappush,heappop
from types import SimpleNamespace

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
        assert rebuilt==z.counts
        self.index=SimpleNamespace(circuit=c,signs=z.signs,on=z.on,counts=rebuilt,visible=z.visible)

def run(name):
    from pathlib import Path
    import ast
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    n=z.counts[d]
    m=len(args[-1])
    orig=Budget()
    expected=votes(z,d,m,orig)[0]
    gc.collect()
    f=Group(z)
    w=Budget()
    counts,needed=f.gradient(d,m,w)
    assert counts==expected
    opt=Budget()
    size=1+sum(b for _,_,b in args[-1])
    weights=[(100000*(n-2*counts[j])+30*n*b)*size-b for j,(_,_,b) in enumerate(args[-1])]
    actual=f.optimize(d,needed,weights,opt)+100000*sum(counts)*size
    prior=Path(__file__).parent.parent/'rounded785'/(name+'.log')
    r=next(l for l in prior.read_text().splitlines() if l.startswith('curve '))
    b,h=ast.literal_eval(r.split(' ',2)[2])[0]
    assert actual==(100000*h+30*n*b)*size-b
    print('matched',name,d,b,dict(orig),dict(f.work),dict(w),dict(opt))
if __name__=='__main__':run(sys.argv[1])
