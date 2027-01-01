from pathlib import Path
from itertools import accumulate
from reads import Source
from witness import Probe
from summaries import Index
from visibility import syntax
from collections import Counter
import json,sys
here=Path(__file__).resolve().parent
old="e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826"
new="cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012"
def files(d,name):
    r,=json.loads((here.parent/name/'syntax.json').read_text())['results']
    assert r['delta_id']==d and r['status']=='clean'
    return sorted(x['path'] for x in r['files'])
paths=files(old,'F194-switch')
assert len(paths)==84 and set(paths)<=set(files(new,'F200-summary'))
base=tuple(Probe(Source(new,k),bool(i%7==0)^(i not in (0,1,42,43,82,83))) for i,k in enumerate(paths))
mixed={0:Probe(Source(old,paths[0]),base[0].expected_fault),1:Probe(base[2].source,base[1].expected_fault)}
edits=[dict(enumerate(base)),mixed,mixed,{i:base[i] for i in mixed}]
def run(native):
    calls=[]
    for reuse in (False,True):
        known={}
        def read(d,names):
            missing=[n for n in names if Source(d,n) not in known]
            reply={n:known[Source(d,n)] for n in names if n not in missing}
            if missing:
                assert len(calls)<14
                calls.append((d,len(missing)))
                reply.update(syntax(d,missing) if native else dict.fromkeys(missing,False))
            return reply
        I=Index(base,2,"rotate",read)
        for update in edits:
            p=I.panel
            if reuse:
                known={z.source:z.expected_fault^bool(I.prefix(i+1)-I.prefix(i)) for i,z in enumerate(p)}
            start=len(calls)
            result=I.replace(update)
            assert result.writes==0 and not result.waves
            direct=tuple(update.get(i,z) for i,z in enumerate(p))
            assert I.panel==direct
            assert list(map(I.prefix,range(85)))==list(accumulate((z.expected_fault for z in direct),initial=0))
            if reuse:
                fresh={z.source for z in direct}-{z.source for z in p}
                minimum=sum((a+63)//64 for a in Counter(z.delta for z in fresh).values())
                assert minimum==len(calls)-start
            print('native' if native else 'dry',reuse,len(update),result.writes,len(calls)-start,sum(c for d,c in calls[start:]))
    return calls
expected=run(False)
print('call plan',[(d[:8],k) for d,k in expected])
assert len(expected)<=14
if '--native' in sys.argv:
    assert run(True)==expected
    print('native confirmed',len(expected))
