from factored_spectrum import FactoredProof,Histograms
from ablate838 import cases,inputs,gc,json,Path
from collections import Counter
from unittest.mock import patch
E=Path(__file__).parent

class Trace(Histograms):
    def __init__(self,*args):
        super().__init__(*args)
        self.ids=[0,1]
        self.span=[0,0]
        self.width=[0,0]
        self.pool={}
    def classify(self,table):
        for node in self.dd.nodes[len(self.ids):]:
            l,(a,x),(b,y)=node
            self.work.charge('bool',1,160000)
            u,v=self.ids[a],self.ids[b]
            self.ids.append(u if u==v else self.pool.setdefault((l,u,v),len(self.pool)+2))
            self.span.append(max(self.span[a]+x,self.span[b]+y))
            self.width.append(1+max(self.width[a],self.width[b]))
        hist=Counter(self.ids[n] for n in table)
        return [len(table),len(hist),max(hist.values()),max(self.span[n] for n in table),max(self.width[n] for n in table)]
    def join(self,left,right):
        p=self.work['proof']
        t=super().join(left,right)
        self.trace.append([self.tag,len(left),len(right),*self.classify(t),self.work['proof']-p])
        return t
    def project(self,level,i,visible,cost):
        self.tag=[level,i,visible]
        super().project(level,i,visible,cost)

def run(args,r):
    Trace.trace=r['trace']=[]
    with patch('factored_spectrum.Histograms',Trace):
        z=FactoredProof(*args)
    r.update(work=z.work,arithmetic=z.arithmetic)

if __name__=='__main__':
    for k,j,args in cases():
        if k!=143:continue
        for tag,data in inputs(args):
            if tag not in ['provider','both']:continue
            gc.collect()
            out=dict(j=j,tag=tag)
            try:run(data,out)
            except OverflowError as exc:out['unknown']=str(exc)
            print(json.dumps(out,sort_keys=True),flush=True)
