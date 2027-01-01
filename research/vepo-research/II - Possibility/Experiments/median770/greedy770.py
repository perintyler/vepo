from gradient769 import *
from shape764 import get
def greedy(key,args):
    z=EffectSpectrum(*args,delay=8)
    d,v=get(key)
    assert z.counts=={d+j:x for j,x in enumerate(v) if x}
    print('compiled',dict(z.work))
    for d in [min(z.counts),max(z.counts,key=z.counts.get)]:
        w=Budget()
        try:
            x=gradient(z,d,len(args[-1]),w)
            print('ok',d,dict(w))
            print('counts',key,d,x)
        except OverflowError as e:print('unknown',d,str(e),dict(w))
for key,args in cases():
    if key=='greedy':
        try:greedy(key,args)
        except OverflowError as e:print('compilation',str(e))
        break
