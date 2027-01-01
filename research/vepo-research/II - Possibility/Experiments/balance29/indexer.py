from math import log2
from collections import Counter
from heapq import heapify,heappush,heappop
from dataclasses import dataclass
import sys,json
from pathlib import Path

@dataclass
class Meter:
    updates:int=0
    cells:int=0
    visits:int=0
    def step(self):
        if self.visits>=1000000: raise OverflowError('decode limit')
        self.visits+=1

def polynomial(weights,meter):
    degree=sum(weights)
    if degree>100000: raise OverflowError('degree')
    n=degree//2+1
    if meter.cells+n>100000: raise OverflowError('cells')
    meter.cells+=n
    mult=Counter(weights)
    coeff=[1<<mult.pop(0,0)]
    rings=[(w,w*m,[0]*w) for w,m in mult.items() if w<n]
    if meter.updates+len(rings)*(n-1)>2000000: raise OverflowError('updates')
    meter.updates+=len(rings)*(n-1)
    for j in range(1,n):
        numerator=0
        for w,f,buffer in rings:
            if j<w: continue
            v=coeff[j-w]-buffer[j%w]
            buffer[j%w]=v
            numerator+=v*f
        c,r=divmod(numerator,j)
        assert not r and c>=0
        coeff.append(c)
    return coeff

def expanded(weights):
    cells=[1]
    updates=0
    for w in sorted(weights):
        if updates+len(cells)>60000000: raise OverflowError('secondary')
        updates+=len(cells)
        cells.extend([0]*w)
        for j in range(len(cells)-1,w-1,-1): cells[j]+=cells[j-w]
    return cells,updates

class Part:
    def __init__(self,meter,weights,bit=None,l=None,r=None):
        self.left=l
        self.right=r
        self.bit=bit
        self.meter=meter
        self.weights=weights
        self.degree=sum(weights)
        self.coeff=polynomial(weights,meter)

    def at(self,x):
        return self.coeff[min(x,self.degree-x)] if 0<=x<=self.degree else 0

    def splits(self,x):
        for a in range(max(0,x-self.right.degree),min(x,self.left.degree)+1):
            self.meter.step()
            yield a,self.left.at(a),self.right.at(x-a)

    def read(self,x,k):
        assert 0<=k<self.at(x)
        if self.bit!=None: return self.bit if x or k else 0
        for a,u,v in self.splits(x):
            if k<u*v:
                i,j=divmod(k,v)
                return self.left.read(a,i)|self.right.read(x-a,j)
            k-=u*v
        raise ValueError

    def locate(self,mask):
        if self.bit!=None:
            chosen=bool(mask&self.bit)
            return self.degree*chosen,int(chosen and not self.degree)
        a,i=self.left.locate(mask)
        b,j=self.right.locate(mask)
        k=0
        for x,u,v in self.splits(a+b):
            if x==a: return a+b,k+i*v+j
            k+=u*v
        raise ValueError

class Index:
    def __init__(self,weights,lower):
        meter=self.meter=Meter()
        heap=[(w+1,k,Part(meter,[w],1<<k)) for k,w in enumerate(weights)]
        heapify(heap)
        serial=len(heap)
        if not heap: heap=[(1,0,Part(meter,[],0))]
        while len(heap)>1:
            a,_,x=heappop(heap)
            b,_,y=heappop(heap)
            p=Part(meter,x.weights+y.weights,None,x,y)
            heappush(heap,(a+b,serial,p))
            serial+=1
        self.root=heap[0][2]
        self.low=max(0,lower)
        self.high=self.root.degree-self.low
        self.count=sum(self.root.at(i) for i in range(self.low,self.high+1))
    def decode(self,k):
        self.meter.visits=0
        if not 0<=k<self.count: raise IndexError
        for x in range(self.low,self.high+1):
            self.meter.step()
            if k<self.root.at(x): return self.root.read(x,k)
            k-=self.root.at(x)
        raise ValueError
    def encode(self,y):
        self.meter.visits=0
        if y<0 or y>>len(self.root.weights): raise ValueError
        w,k=self.root.locate(y)
        if not self.low<=w<=self.high: raise ValueError
        for x in range(self.low,w):
            self.meter.step()
            k+=self.root.at(x)
        return k

def audit(arms):
    for tag,pct,g,m,t,k,w in arms:
        q=t-m['guaranteed']
        p=Meter()
        coeff=polynomial(w,p)
        control,steps=expanded(w)
        assert all(x==coeff[min(i,len(control)-1-i)] for i,x in enumerate(control))
        size=sum(control[max(0,q):len(control)-max(0,q)])
        print(tag,pct,'bits',log2(size) if size else None,'vs',k,'updates',p.updates,steps,'count',size)
        try: index=Index(w,q)
        except OverflowError as ex:
            print('index capped',ex)
            continue
        assert index.count==size
        visits=[]
        if size:
            for j in [0,size//3,size//2,size-1]:
                x=index.decode(j)
                visits.append(index.meter.visits)
                assert index.encode(x)==j
                visits.append(index.meter.visits)
                y=x^((1<<len(w))-1)
                assert index.decode(index.encode(y))==y
        print('index',index.meter.cells,index.meter.updates,max(visits,default=0))
if __name__=='__main__': audit(json.loads(Path(sys.argv[1]).read_text()))
