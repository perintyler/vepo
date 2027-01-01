from rounded785 import *
def check(name):
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    layer=Layer(z,d,[b for _,_,b in args[-1]])
    print('setup',name,d,layer.total,dict(z.work),dict(layer.work))
    for lo,hi in [band]:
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
        if name=='double':
            import ast
            from pathlib import Path
            old=Path(__file__).parent.parent/'between784/narrow.log'
            expected=ast.literal_eval(old.read_text().split('curve double ')[1])
            assert all(x in r for x in expected)
        if lo==10:
            inner=list(range(1,len(r)-1))
            ids=inner if len(inner)<=8 else [inner[0],inner[-1]]
            for i in ids:
                x,h=r[i-1]
                y,k=r[i+1]
                # Chord of the neighbors lies strictly between adjacent slopes
                v=Budget()
                point=endpoint(layer,y-x,h-k,1,v)
                assert (point[0]+layer.fixed,point[1])==r[i]
                print('probe',i,dict(v))
        return

import sys
band=(19,24) if len(sys.argv)>2 else (10,30)
check(sys.argv[1])
