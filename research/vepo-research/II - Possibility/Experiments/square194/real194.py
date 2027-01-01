from engine194 import *
import re,gc
rows=(Path(__file__).parent.parent/'navigator192'/'audit.log').read_text().splitlines()
for (t,p,rr),line in zip(inputs(),rows,strict=True):
    assert line.startswith(t+" ")
    size=int(re.search("'legal': ([0-9]+)",line)[1])
    for rev in (False,True):
        try:
            d,h,a,summary=solve(p,rev)
            for x,y,r,*_ in rr:
                assert d.evaluate(h,x,y)==r[3] and d.evaluate(a,x,y)==r[1]
            weighted,plain,hist=d.histogram(h)
            _,_,direct=d.histogram(a)
            assert sum(hist.values())==sum(direct.values())==size*size and hist[0]==size
            print(t,rev,summary,weighted,plain,size,max(hist),max(direct),sum(i*v for i,v in hist.items()),sum(i*v for i,v in direct.items()),flush=True)
            print('graph',t,rev,json.dumps([hist,direct],separators=(',',':')),flush=True)
            del d
        except OverflowError as ex:print(t,rev,'cap',ex,flush=True)
        gc.collect()
print(W)
