from factored_spectrum import Histograms,FactoredSpectrum,Infeasible,FactoredProof,Edge
from collections import defaultdict
from unittest.mock import patch

def group(cells,swap):
    rows=defaultdict(list)
    for i,j,f in cells:
        if swap:i,j=j,i
        rows[i].append((j,f))
    rect=defaultdict(list)
    for i,r in rows.items():
        m=min(v for j,v in r)
        rect[tuple((j,v-m) for j,v in r)].append((i,m))
    return [(r,tuple(l)) if swap else (tuple(l),r) for r,l in rect.items()]

class Rect(Histograms):
    def join(self,left,right):
        w=self.work
        size=len(left)*len(right)
        if size>40000 or self.mode=='orig':
            return super().join(left,right)
        w.charge('products',size,2000000)
        groups=defaultdict(list)
        for i in left:
            for j in right:
                n,f=self.dd.minimum([([(i,0),(j,0)],0)])
                if n:groups[n].append((i,j,f))
        if not groups:raise Infeasible('empty join')
        def make(data):
            seen={}
            def combine(row):
                if row not in seen:
                    w.charge('visits',len(row))
                    ans=None
                    for i,f in row:
                        term=data[i].moved(f)
                        ans=term if ans is None else self.circuit.plus(ans,term)
                    seen[row]=ans
                return seen[row]
            return combine
        a,b=make(left),make(right)
        table={}
        for n,cells in groups.items():
            w.charge('feasible',len(cells))
            w.charge('group',len(cells)*(2 if self.mode=='best' else 1))
            if self.mode=='best':
                rect=min([group(cells,t) for t in [False,True]],key=len)
            else:rect=group(cells,self.mode=='column')
            w.charge('rectangles',len(rect))
            for x,y in rect:self.add(table,(n,0),self.circuit.times(a(x),b(y)))
        return table

def build(args,mode,cls=FactoredSpectrum):
    Rect.mode=mode
    with patch('factored_spectrum.Histograms',Rect):
        return cls(*args)
