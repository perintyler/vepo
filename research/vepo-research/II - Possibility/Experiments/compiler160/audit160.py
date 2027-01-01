from mix157 import instances,Groups,expand,front
from workload_paths import *
from workload_geometry import dot
from workload_orders import select
from pathlib import Path
from fractions import Fraction
import json
E=Path(__file__).parent
def data(name):return json.loads((E/(name+'.json')).read_bytes())
def audit():
    a,b=data('compiled'),data('checked')
    assert data('real')=={'126':a['126']}
    W=data('../rescue156/weights')
    assert len(a)==len(b)==16
    for t,G,r,P,opts in instances():
        d=a[t]
        plan=d['plan']
        check=b[t]
        assert plan==check['plan'] and select(plan,[1,2,3])==check['selected']
        assert d['observer']['weights'][1:]==[sum(W[t+'-'+m]) for m in ['client','log']]
        groups=Groups(r['paths'],r['rules'])
        H=[expand(g) for g in G]
        first=[[1<<i for i in insertion(groups,h.a,h.b,Work())[0]] for h in H]
        seeds=[front(G,q) for q in first]
        many=[front(G,q) for q in opts]
        reps=[]
        for rec in plan['paths']:
            F=front(G,[1<<i for i in rec['order']])
            assert list(map(list,F))==rec['peaks']
            reps.append(F)
        peaks=[]
        for i in range(41):
            for j in range(41-i):
                p=(i,j,40-i-j)
                def best(rows):return min(max(dot(p,v) for v in row) for row in rows)
                value=best(reps)
                assert Fraction(*select(plan,p)['peak'])==Fraction(value,40)
                delta=[best(rows)-value for rows in [seeds,many]]
                assert min(delta)>=0
                peaks.append(delta)
        perf=[(sum(v>0 for v in col),str(Fraction(max(col),40))) for col in zip(*peaks)]
        w=d['work']
        print(t,len(plan['menu']),plan['regret'],w.get('nodes'),w.get('ideals'),w.get('added',0),check['work'].get('nodes'),perf,flush=True)
if __name__=='__main__':audit()
