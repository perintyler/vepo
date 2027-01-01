from effect_consensus import votes,bounded
from effect_spectrum import EffectSpectrum,Budget
from main711 import data
from collections import Counter,defaultdict
from typing import NamedTuple
import sys,gc

class Edge(NamedTuple):
    gate:int
    proof:int
    shift:int
    bits:int

class Factor:
    def __init__(self,z):
        self.index=z
        self.names=sorted(z.visible)
        assert len(self.names)<=8192
        self.work=w=Budget()
        bits={v:1<<j for j,v in enumerate(self.names)}
        c=z.circuit
        self.nodes=[None]
        pool={}
        done={0:(0,0)}
        def edge(e,relative=0):
            p,m=done[e.proof]
            assert p or e.gate==0
            return Edge(e.gate,p,e.shift-relative,m)
        def intern(op,a,b):
            if a>b:a,b=b,a
            key=op,a,b
            if key not in pool:
                w.charge('nodes',1,200000)
                pool[key]=len(self.nodes)
                self.nodes.append(key)
            else:w.charge('reuse',1)
            return pool[key]
        for p in c.live:
            w.charge('live',1)
            op,x,y,h=c.proofs[p]
            if op=='lit':
                u,m=done[x.proof]
                assert not m&bits.get(y,0)
                done[p]=u,m|bits.get(y,0)
            elif op=='mul':
                a,b=edge(x,x.shift),edge(y,y.shift)
                assert h==x.shift+y.shift and not a.bits&b.bits
                u=a.proof or b.proof
                if a.proof and b.proof:
                    u=intern(op,a._replace(bits=0),b._replace(bits=0))
                done[p]=u,a.bits|b.bits
            else:
                a,b=edge(x,h),edge(y,h)
                common=a.bits&b.bits
                done[p]=intern(op,a._replace(bits=a.bits^common),b._replace(bits=b.bits^common)),common
        self.root=edge(c.root)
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
        fan=Counter(e.proof for p in needed for e in self.nodes[p][1:])
        tables={0:{0:0}}
        for p in sorted(needed):
            w.charge('live',1)
            op,x,y=self.nodes[p]
            row=tables[p]={}
            w.charge('states',len(needed[p]),2000000)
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
    f=Factor(z)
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
