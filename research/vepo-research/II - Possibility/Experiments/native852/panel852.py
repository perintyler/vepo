import sys,json,gc
from pathlib import Path
from paired_radius import closest,recover
from effect_spectrum import Budget
from donors837 import cases
from itertools import groupby
E=Path(sys.argv[1])
def rows(path):return list(map(json.loads,(E.parent/path).read_text().splitlines()))
prior={r['key']:r for r in rows('runs850/main.log') if r['tag']=='provider'}
prior[143]['visible']=rows('ground851/normal.log')[0]['visible']
for k,g in groupby(cases(),lambda arg:arg[0]):
    (_,_,args),(_,_,new)=g
    x,B,F,D,K=args
    for shared in [False,True]:
        gc.collect()
        ref=prior[k]['physical' if shared else 'visible']
        work=Budget()
        z=closest(x,new[0],B,F,K,shared,work)
        assert list(z.pair)==ref['pair']
        assert [[i,s-i] for l,h,s in z.runs for i in range(l,h+1)]==ref['front']
        assert sorted(z.changes)==ref['delta']
        (A,L,_,_),(C,R,_,_)=recover(x,new[0],B,F,K,z)
        assert [[i for i in sorted(v) if v[i]] for v in (A,C,L,R)]==ref['bits']
        print(json.dumps(dict(key=k,physical=shared,radius=z.radius,runs=z.runs,work=work),sort_keys=True),flush=True)
r=json.loads((E/'stage.log').read_text())
assert r['radius_gap']==1
for key in ['visible','physical']:
    b=r[key]
    assert b['status']=='optimal' and b['distances']==prior[215][key]['pair']
    assert [s['start'] for s in b['sides']]+[s['end'] for s in b['sides']]==prior[215][key]['bits']
