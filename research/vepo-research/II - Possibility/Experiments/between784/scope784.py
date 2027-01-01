from between784 import *
def check(name):
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    layer=Layer(z,d,[b for _,_,b in args[-1]])
    print('setup',name,d,layer.total,dict(z.work),dict(layer.work))
    for lo,hi in [(10,30),(19,24)]:
        gc.collect()
        probes=[Budget(),Budget()]
        w=Budget()
        try:r=between(layer,lo,hi,100000,w,probes)
        except OverflowError as e:
            print('unknown',name,lo,hi,str(e),dict(w),[dict(p) for p in probes])
            continue
        print('result',name,lo,hi,len(r),r[0][0],r[-1][0],dict(w),[dict(p) for p in probes])
        print('curve',name,r)
        if name=='double':
            assert max(b for b,h in r if b<=65536)==64173
            assert min(b for b,h in r if b>65536)==69436
        return
for name in ['greedy','double']:
    gc.collect()
    memory()
    check(name)
