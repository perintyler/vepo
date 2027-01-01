from select_boxes import *
from indexer import audit
from math import log2
extra=[]
for tag,f,g,off in instances():
    if tag=='relative': continue
    pct=90 if tag=='02hunk' else 99
    center=mean.frontier(g,f,off=off)
    ordinary=floors.frontier(g,f,off=off)
    t=(ordinary[0].guaranteed*pct+99)//100
    k=floors.at_least(ordinary,t).optional.bit_count()
    for d in ((1097,1096) if tag=='02hunk' else (18,)):
        best=center[d]
        worst=value(best.low,g)+sum(min(x,0) for i,x in enumerate(g) if best.optional>>i&1)
        m=Menu(best.low,best.high,worst,worst)
        w=[abs(x) for i,x in enumerate(g) if m.optional>>i&1]
        assert 2*worst+sum(w)==best.guaranteed
        certify(m,f,g,0)
        print('post',d,m.guaranteed,t)
        extra.append([tag,pct,g,asdict(m),t,k,w])
audit(extra)
Path(sys.argv[2]).write_text(json.dumps(extra)+'\n')
