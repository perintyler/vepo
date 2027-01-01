from trace873 import *
from route_address import Prefix,pins
from spectrum_circuit import Edge
from unittest.mock import patch
from heapq import heapify,heappop,heappush
E=Path(__file__).parent

class Dynamic(Prefix):
    def __init__(self,*args):
        self.span=[0]
        super().__init__(*args)
        self.initial=dict(self.work)
    def gate(self,mul,a,b):
        i=self.index._gate(mul,a,b)
        if i==len(self.span):
            x,y=self.span[a[0]]+a[1],self.span[b[0]]+b[1]
            self.span.append(x+y if mul else max(x,y))
        return i
    def product(self,ids):
        if not ids:return 0
        self.work.charge('join',len(ids)*len(ids).bit_length())
        heap=[(self.span[i],i) for i in ids]
        heapify(heap)
        while len(heap)>1:
            x,i=heappop(heap)
            y,j=heappop(heap)
            p=self.gate(True,(i,0),(j,0))
            heappush(heap,(self.span[p],p))
        return heap[0][1]
    def evaluate(self,p):
        op,a,b,base=self.proof.proofs[p]
        x=self.value[a.proof]
        if op=='lit':return None if -b in self.fixed else x
        y=self.value[b.proof]
        if op=='add':
            if x is not None:x=x.moved(a.shift-base)
            if y is not None:y=y.moved(b.shift-base)
            if x is None or y is None:return x or y
        elif x is None or y is None:return None
        s,t=x.gate or (),y.gate or ()
        n=len(s)+len(t)
        self.work.charge('factor',n+1)
        self.work.charge('order',n*n.bit_length())
        if op=='mul':return Edge(tuple(sorted(s+t)),x.shift+y.shift,0)
        u,v=Counter(s),Counter(t)
        both=u&v
        common=list(both.elements())
        self.work.charge('extracted',len(common))
        g=self.product(list((u-both).elements()))
        h=self.product(list((v-both).elements()))
        shift=min(x.shift,y.shift)
        node=self.gate(False,(g,x.shift-shift),(h,y.shift-shift))
        return Edge(tuple(sorted(common+[node])),shift,0)
    def count(self):
        p=self.root.proof
        e=self.value[p]
        if e is None:return 0,0
        self.value[p]=Edge(self.product(e.gate or ()),e.shift,0)
        try:return super().count()
        finally:self.value[p]=e

def ranked(route,K,r):
    A,C=route.start,route.end
    d=sum(A[i]!=C[i] for i in A)
    def make(*args):
        z=Dynamic(*args)
        r.setdefault('initial',[]).append(z.initial)
        return z
    with patch('route_address.Prefix',make):
        return select(A,C,route.rows,K,d//2,(d+1)//2,None,r)

if __name__=='__main__':
    old={r['key']:r for r in map(json.loads,(E.parent/'trace873/main.log').read_text().splitlines())}
    for row,route,K,w in panel():
        r=dict(key=row['key'],work=w)
        prior=old[row['key']]
        try:
            mid=ranked(route,K,r)
            assert prior['volume']==r['volume']
            steps,split=route.expand(mid,w)
            r.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]))
            if 'steps' in prior:
                for t in ('active','selected','target','steps','split','lo','hi'):assert r[t]==prior[t]
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
