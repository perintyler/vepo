from effect_spectrum import EffectSpectrum
from order_blocks import Work
from scope719 import cases
from shape764 import get
from effect_prices import witness
import gc
def trial(key,args):
    gc.collect()
    delay=8 if key==((16,0),5) else 2
    try:
        z=EffectSpectrum(*args,delay=delay)
        d,c=get(key)
        assert z.counts=={d+j:x for j,x in enumerate(c) if x}
        w=Work()
        for t in sorted({min(z.counts),max(z.counts,key=z.counts.get),max(z.counts)}):
            for r in sorted({0,z.counts[t]//2,z.counts[t]-1}):
                x=z.select(t,r,w)
                assert z.address(x,w)==(t,r)
                w["roundtrips"]+=1
                if t==max(z.counts) and r==z.counts[t]-1:
                    bill,_,_,work=witness(*args,x,t)
                    print("direct",key,bill,dict(work))
        print("ok",key,dict(z.work),dict(w))
    except OverflowError as e:print("unknown",key,str(e))
for key,args in cases():trial(key,args)
