from pathlib import Path
import sys,json
from unittest.mock import patch
from collections import Counter
from source import fetch
from dictionaries import source_graph
from peel import Data
from baseline import Baseline,improve
from migration_order import Scheduler,Budget
from migration_check import verify
from order_total import solve
from products import bits
import cumulative,pair_synthesis
E=Path(__file__).resolve().parent

def test(refs,old,new):
    w=Counter()
    ids,g,m=source_graph(old,new,w)
    names=[p for p in sorted(old.keys()|new.keys()) if old.get(p,b'')!=new.get(p,b'')]
    n=w['file_bits']
    assert n==len(names)
    def reuse(a,b,stats):
        assert a is old and b is new
        for key,v in w.items():stats[key]=v
        return ids,g,m
    f=Data((g,m,n))
    row=dict(refs=refs,files=names,roots=len(ids),observer=w,
             patterns=sorted([a.bit_count(),b.bit_count(),(a&b).bit_count()] for a,b in zip(f.a,f.b) if a))
    def attempt(fn):
        try:return fn()
        except (ValueError,OverflowError,AssertionError) as err:return dict(error=type(err).__name__,reason=str(err))
    with patch.object(cumulative,'source_graph',reuse):
        row['default']=attempt(lambda:cumulative.run(refs,old,new,None,False))
    with patch.object(pair_synthesis,'source_graph',reuse):
        row['dictionary']=attempt(lambda:pair_synthesis.synthesize(old,new))
    row['initial']=Scheduler(names,f.a,f.b,Budget()).solve()
    t=Baseline(f)
    path=t.bridge(f.U)
    steps=0
    while steps<80:
        nextpath=improve(t,path)
        if not nextpath:break
        path=nextpath
        steps+=1
    values=list(map(f.cost,path))
    row['insertion']=dict(work=t.w,peak=max(values),total=sum(values),steps=steps)
    if n:
        (bound,C),best=f.peel(False)
        q=f.s
        pairs={str(b.bit_length()):q.pack(C,b) for b in bits(C) if q.forced(C,b)<best}
        idx=[(x^y).bit_length()-1 for x,y in zip(path,path[1:])]
        plan=dict(core=C,lower=best,upper=max(values),misses=values,order=[names[i] for i in idx],pairs=pairs)
        x=verify(names,f.a,f.b,plan,q.charge)
        assert f.concrete(x)==max(values)
        row['peel']=dict(plan=plan,work=q.charge.__self__,visits=f.d.visits)
        row['combined']=attempt(lambda:solve(names,f.a,f.b,plan))
    return row,(g,m,n)
def run(folder):
    index=json.loads((E/'sources.json').read_bytes())
    h=(E/'history.txt').read_text().splitlines()
    pins=(E/'pins.txt').read_text().splitlines()
    out={}
    for i in range(0,len(pins),2):
        refs=pins[i:i+2]
        tag=str(h.index(refs[0]))
        row,graph=test(refs,*(fetch(index,folder,r) for r in refs))
        out[tag]=dict(row,graph=graph)
        summary=lambda target:row.get(target,{}).get('total',row.get(target,{}).get('reason','none'))
        bounds=lambda p:(p['lower'],p['upper'])
        print(tag,len(row['files']),row['roots'],bounds(row['initial']),summary('default'),
              bounds(row['peel']['plan']) if 'peel' in row else '-',summary('combined'),row['insertion']['total'],
              row['dictionary'].get('status'),row['dictionary'].get('worst'),flush=True,file=sys.stderr)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':run(sys.argv[1])
