from smoke634 import *
from translate_callers import Translator
from types import SimpleNamespace
from itertools import chain
from tree633 import instance
from verify631 import evaluate
from proof630 import lift
import json
def run():
    V,C,D=inputs()[:3]
    _,G,_=inputs628('ground')
    k=[("",j,*D.get(j,(1,1))) for j in range(max(D)+1)]
    p=SimpleNamespace(chunks=k,a=SimpleNamespace(source=set(V),gates={}),mapping="control")
    def inv(rows):
        return SimpleNamespace(older=set(D),newer=set(D),problem=p,clauses=rows)
    t=Translator(inv(C),inv(G))
    out=json.loads(Path(__file__).with_name('stage.log').read_text())
    reference=next(l.split(' ',2)[2] for l in (Path(__file__).parent.parent/'movement630/narrow.log').read_text().splitlines() if l.startswith('hist '))
    assert sorted(t.histogram.items())==literal_eval(reference)
    for tag,value in t.summary().items():
        if tag not in ('mapping','distances','work'):assert out[tag]==value
    assert t.histogram=={int(k):v for k,v in out['distances'].items()}
    assert out['status']=='optimal' and out['advance']==[126,596,600,608,634]
    selected=out['selected']
    assert selected['target']['formatter']['recursive'] and selected['target']['formatter']['batch']
    left,right,key,W,o,x,y,target,prog,diag,seed,O=instance()
    assert o==list(t.source.order) and t.labels==key and list(t.decoder.order)==O
    from narrow630 import compare
    H,get,clear=compare(o,x,target,Work())
    assert H==t.histogram
    w=Work()
    for X in chain([t.source.select(0)],(get(k,v//2) for k,v in H.items())):
        i=t.source.rank(X)
        old,new,j=t.select(i)
        Y=evaluate(o,X,prog)[0]
        assert t.target.select(j)==Y
        if not i:
            assert sorted(new)==selected['retained'] and sorted(old-new)==selected['removed']
        for z,r,Z,active in [(left,t.before,X,old),(right,t.after,Y,new)]:
            model=r.witness(active,w)
            assert {k for k,v in model.items() if v}==lift(z,key,Z,w)
        w['compared']+=1
    print("parity",dict(w),selected['distance'],selected['audit']['active'])
if __name__=="__main__":run()
