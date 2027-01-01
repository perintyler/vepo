from pathlib import Path
import sys,json
import mean,floors
from dataclasses import asdict
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'menus26'))
from measure import frames,certify
from menus import Menu

def value(x,g):
    return sum(v for i,v in enumerate(g) if x>>i&1)

def instances():
    for tag,f,g in frames():
        if tag=='02hunk': yield tag,f,g,0
        if tag=='relative':
            yield tag,f,g,0
            yield 'frozen',f,g,16528350247886459560174

def arms():
    for tag,f,g,off in instances():
        ordinary=floors.frontier(g,f,off=off)
        center=mean.frontier(g,f,off=off)
        assert center[0].guaranteed==2*ordinary[0].guaranteed
        assert len(center)==len(ordinary)
        for percent in (90,75,99):
            threshold=(ordinary[0].guaranteed*percent+99)//100
            ref=floors.at_least(ordinary,threshold)
            best=mean.at_least(center,2*threshold)
            assert not best.high&off
            floor=value(best.low,g)+sum(min(x,0) for k,x in enumerate(g) if best.optional>>k&1)
            weights=[abs(x) for k,x in enumerate(g) if best.optional>>k&1]
            assert 2*floor+sum(weights)==best.guaranteed
            q=Menu(best.low,best.high,floor,floor)
            certify(q,f,g,0)
            yield tag,percent,g,q,threshold,ref.optional.bit_count(),weights

if __name__=='__main__':
    rows=[]
    for tag,pct,g,m,t,k,w in arms():
        total=sum(w)
        print(tag,pct,'independent',k,'center',len(w),'degree',total,'excess',2*(m.guaranteed-t)+total,'positive',sum(bool(i) for i in w),'values',len(set(w)))
        rows.append([tag,pct,g,asdict(m),t,k,w])
    Path(sys.argv[2]).write_text(json.dumps(rows)+'\n')
