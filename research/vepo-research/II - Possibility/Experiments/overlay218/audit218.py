from graph213 import allcases
from overlay_menu import Overlay
from count213 import graphs,Flow
from closure import _cut
from random import Random
from pathlib import Path
import sys,json
rng=Random(218)
records=Path(__file__).parent.parent/'menus217'/'main.log'
wanted={s[:3]:json.loads(s[s.index('['):s.index(']')+1])for s in records.read_text().splitlines()if s[0].isdigit()}
for (t,ids,files),(tag,n,R),k in zip(allcases(sys.argv[1:]),graphs(),[1,2,5,1,4,2,4,1,2],strict=True):
    assert t==tag
    service=Overlay(*files)
    g=service.groups
    assert [list(r)for r in service.terms]==[r[:4] for r in R]
    assert len(service.roots)==n
    assert service.bases==wanted[t][-k:]
    assert service.summary()['minimum_bounds']==[k,k]
    flow=Flow()
    rules=[(-b.bit_length(),j.bit_length())for b,row in g.pred.items()for j in __import__('products').bits(row)]
    for m in [0,(1<<n)-1,*service.witnesses.values()]+[rng.getrandbits(n)for _ in range(6)]:
        out=service.answer(service.names(m))
        gains=[0]*len(g.ids)
        old=0
        for a,b,c,y,_ in R:
            old+=c*int(bool(m&a))
            if y:gains[y.bit_length()-1]+=c*(int(bool(m&a))-int(bool(m&b)))
        gain,*_=_cut(gains,rules,0,0,flow)
        assert old-gain==out['overlay_bytes']==sum(len(files[2].get(p,b''))for p in out['overlay'])
        for x,v in service.witnesses.items():
            if v==m:assert out['base']==hex(x)
    print(t,n,k,service.summary()['witnesses'],flow.arc_visits,service.work,flush=True)
