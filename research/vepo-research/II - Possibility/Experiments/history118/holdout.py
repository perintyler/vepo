from pathlib import Path
import json,sys
from unittest.mock import patch
from collections import Counter
from source import fetch
from dictionaries import source_graph
from endpoint import Family, bits
from moves import Layout,improve
import migration,pair_synthesis

E=Path(__file__).resolve().parent
def run(folder):
    cache=json.loads((E/'sources.json').read_bytes())
    pins=(E/'pins.txt').read_text().splitlines()
    out={}
    for j in range(0,len(pins),2):
        tag=str(120+j*12)
        refs=pins[j:j+2]
        old,new=[fetch(cache,folder,r) for r in refs]
        w=Counter()
        ids,g,m=source_graph(old,new,w)
        def reuse(a,b,stats):
            assert a is old and b is new
            for key,v in w.items():stats[key]=v
            return ids,g,m
        row=out[tag]={'refs':refs}
        with patch.object(migration,'source_graph',reuse):
            row['schedule']=migration.run(refs,old,new)
        try:
            with patch.object(pair_synthesis,'source_graph',reuse):
                row['twins']=pair_synthesis.synthesize(old,new)
        except (OverflowError,ValueError) as err:
            row['twins']={'status':str(err)}
        f=Family(fixture=(g,m,w['file_bits']))
        t=Layout(f)
        p=t.bridge(t.U)
        q=improve(t,p) or p
        def check(path):
            x=max(path,key=f.cost)
            assert f.concrete(x)==f.cost(x)
            return f.cost(x)
        row['backward']=check(p)
        row['insertion']=check(q)
        row['graph_visits']=f.d.visits
        row['baseline']=t.w
        plan=row['schedule']['plan']
        print(tag,w['file_bits'],len(ids),plan['lower'],plan['upper'],row['backward'],row['insertion'],row['twins']['status'],row['twins'].get('worst'),file=sys.stderr,flush=True)
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':run(sys.argv[1])
