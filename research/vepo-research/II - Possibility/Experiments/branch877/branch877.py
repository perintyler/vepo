from split876 import *
from effect_spectrum import EffectSpectrum
from spectrum_circuit import Circuit,UNIT
from unittest.mock import patch
from collections import defaultdict
from heapq import heapify,heappop,heappush
E=Path(__file__).parent

class Compiler:
    def __init__(self,circuit,vis,cost):
        self.c=circuit
        self.w=circuit.work
        self.vis=vis
        self.cost=cost
        self.memo={}
    def attach(self,edge,fixed):
        if edge is None:return
        for t in sorted(fixed):
            edge=edge.moved(self.cost[t])
            if abs(t) in self.vis:edge=self.c.label(edge,t)
        return edge
    def branch(self,V,rows,t,depth):
        state=simplify_units([(t,),*rows],self.w)
        if not state:return
        f,rest=state
        assert t in f
        part=self.solve(V-set(map(abs,f)),frozenset(rest),depth+1)
        return self.attach(part,f)
    def solve(self,V,rows,depth=0):
        if not V:
            assert not rows
            return UNIT
        if depth>200:raise OverflowError('depth')
        self.w['depth']=max(depth,self.w['depth'])
        key=frozenset(V),rows
        if key not in self.memo:
            self.w.charge('memo',1,100000)
            self.w.charge('residual',len(V)+sum(map(len,rows)),2000000)
            self.memo[key]=self.build(V,rows,depth)
        return self.memo[key]
    def build(self,V,rows,depth):
        g,parts=structure(V,rows,self.w)
        if len(parts)>1:
            owner={i:j for j,S in enumerate(parts) for i in S}
            sub=defaultdict(set)
            for c in rows:sub[owner[abs(c[0])]].add(c)
            heap=[]
            for j,S in enumerate(parts):
                edge=self.solve(S,frozenset(sub[j]),depth+1)
                if edge is None:return
                heap.append((len(S),j,edge))
            heapify(heap)
            while len(heap)>1:
                a,i,x=heappop(heap);b,j,y=heappop(heap)
                heappush(heap,(a+b,min(i,j),self.c.times(x,y)))
            return heap[0][2]
        pivot=min((V&self.vis) or V,key=lambda i:(-len(g[i]),i))
        low,high=[self.branch(V,rows,t,depth) for t in (-pivot,pivot)]
        if low is None or high is None:return low or high
        if pivot in self.vis:return self.c.plus(low,high)
        assert not low.proof and not high.proof
        return UNIT.moved(min(low.shift,high.shift))

class Branch(EffectSpectrum):
    def __init__(self,A,H,K,w):
        self.work=w
        V,rows,self.visible,cost,self.on,self.signs,base=quotient(A,H,K,w)
        self.circuit=Circuit(w)
        edge=Compiler(self.circuit,self.visible,cost).solve(V,rows)
        assert edge
        self.counts=self.circuit.finish(edge.moved(base))

def select_at(A,C,H,K,l,h,rank,out):
    def make(x,b,f,d,k):
        assert b==pins(x) and not d
        w=Budget()
        out.setdefault('compilers',[]).append(w)
        return Branch(x,f,k,w)
    with patch('route_address.EffectSpectrum',make):
        return select(A,C,H,K,l,h,rank,out)

if __name__=='__main__':
    old={r['key']:r for r in map(json.loads,(E.parent/'trace873/main.log').read_text().splitlines())}
    for row,route,K,w in panel():
        A,C=route.start,route.end
        d=sum(A[i]!=C[i] for i in A)
        r=dict(key=row['key'],work=w)
        prior=old[row['key']]
        try:
            mid=select_at(A,C,route.rows,K,d//2,(d+1)//2,None,r)
            assert prior['volume']==r['volume']
            steps,split=route.expand(mid,w)
            r.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]))
            if 'steps' in prior:
                for t in ('active','selected','target','steps','split','lo','hi'):assert r[t]==prior[t]
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
