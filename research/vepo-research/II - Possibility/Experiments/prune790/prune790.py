from mine789 import *
from effect_consensus import Layer
from between784 import endpoint
from source_consensus import GUIDE
import ast
from pathlib import Path

class Candidates(EffectSpectrum):
    def __init__(self,*args,delay=8):
        self.work=Budget()
        self.counts={}
        self.discovery=w=Budget()
        rows,payments,flags=formula(*args,w)
        tiny,vis,fixed,expand=reduce_formula(rows,set(flags),w)
        signs={j:expand[i] for i,j in flags.items() if i in expand}
        cost=Counter(expand[i] for i in payments if i in expand)
        laws=rules(tiny,vis,signs,cost,args[-1],w)
        self.banned={x for x,(saving,equal,_,_) in laws.items() if saving>0 and equal}
        back={}
        for i,j in flags.items():
            if j in signs:
                back[signs[j]]=i
                back[-signs[j]]=-i
        rows=rows|{frozenset(-back[t] for t in x) for x in self.banned}
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            self.visible = visible
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            self.circuit = Circuit(self.work)
            builder = Histograms(seq, self.circuit, self.work)
            root = builder.compile(seq, simple, visible, cost, len(payments & fixed))
            del builder
            self.counts = self.circuit.finish(root)
        except Infeasible:
            self.circuit = None


class CandidateLayer(Layer):
    def __init__(self,z,d,prices,total,freq):
        super().__init__(z,d,prices)
        self.total=total
        self.freq=freq
        self.loss.clear()
        for j,s in z.signs.items():
            self.loss[s]+=total-freq[j]
            self.loss[-s]+=freq[j]
        self.constant=sum(total-v if j in z.on else v for j,v in enumerate(freq) if j not in z.signs)
    def _leaf(self,pins,cap,cutoff,slope,work):
        if cutoff<self.constant:return None
        r=super()._leaf(pins,cap,cutoff-self.constant,slope,work)
        return r._replace(loss=r.loss+self.constant) if r else None

def run(name):
    args=data(name)
    prices=[b for _,_,b in args[-1]]
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    old=Layer(z,d,prices)
    n,freq=old.total,old.freq
    counts=z.counts
    print('original',name,d,n,dict(z.work),dict(old.work))
    del z,old
    gc.collect()
    z=Candidates(*args)
    print('compile',name,len(z.banned),dict(z.discovery),dict(z.work))
    assert counts.keys()==z.counts.keys() and all(z.counts[k]<=counts[k] for k in counts)
    layer=CandidateLayer(z,d,prices,n,freq)
    print('survive',name,z.counts[d],n/z.counts[d],layer.constant/n,dict(layer.work))
    home=Path(__file__).parent.parent
    r=next(l for l in (home/'rounded785'/(name+'.log')).read_text().splitlines() if l.startswith('curve '))
    pt=ast.literal_eval(r.split(' ',2)[2])[0]
    w=Budget()
    bill,h=endpoint(layer,100000,30*n,-1,w)
    assert (bill+layer.fixed,h+layer.constant)==pt
    print('matched',name,pt[0],dict(w))
    if name=='double':
        r,work=layer.search(65536,n*43405//100,GUIDE)
        target=(home/'saturate781/scope.log').read_text().splitlines()
        x=[ast.literal_eval(s[s.index('['):]) for s in target if s.startswith('winner ')]
        assert sorted(map(sorted,r.examples))==sorted(x)
        assert r.bill==65536 and r.count==2
        print('solved',r.loss/n,r.bill,r.count,list(map(dict,work)))
if __name__=='__main__':
    try:run(sys.argv[1])
    except OverflowError as e:print('unknown',str(e))
