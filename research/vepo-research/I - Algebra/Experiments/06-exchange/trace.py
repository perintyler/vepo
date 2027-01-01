"""Acquisition schedules. No production stores, secrets, or verifier algorithms."""
from itertools import product
from collections import Counter
import json
from pathlib import Path

def outcome(keys,schedule,policy):
    cache={}
    prior=set()
    acquired=0
    calls=0
    results=[]
    for key,event in zip(keys,schedule):
        if policy=='responses' and key in cache:
            event=cache[key]
        else:
            acquired+=1
            cache[key]=event
        if event=='absent':
            results.append('unavailable')
            continue
        typed=(key,event)
        if policy=='verdicts' and typed in prior:
            results.append('accept')
            continue
        calls+=1
        if event=='success':
            results.append('accept')
            prior.add(typed)
        else:
            results.append('reject')
    return tuple(results),acquired,calls

stats=Counter()
for keys in [('a','a'),('a','b','a'),('a','a','b','a')]:
    for trace in product(['success','absent','invalid'],repeat=len(keys)):
        pure=outcome(keys,trace,'none')
        verdicts=outcome(keys,trace,'verdicts')
        reuse=outcome(keys,trace,'responses')
        assert pure[:2]==verdicts[:2]
        stable=all(len({v for k,v in zip(keys,trace) if k==s})==1 for s in set(keys))
        if stable: assert pure[0]==reuse[0]
        stats['traces']+=1
        stats['stable']+=stable
        stats['changed_on_reuse']+=pure[0]!=reuse[0]
        stats['verifications_skipped']+=pure[2]-verdicts[2]
print(dict(stats))
# a,b point to p, p points to r. The revealed a,b rows alone force p.
# Old pairwise, union and cut walks all agree on the fully readable graph.
# The pairwise schedule consists of two full traversals plus two scoring rows.
requests={'old':'bprapraprbpr','union':'abpr','cut':'ab'}
def compare(keys,failure):
    occurrences=Counter()
    for key in keys:
        occurrences[key]+=1
        if (key,occurrences[key])==failure: return 'unavailable'
    return 'p'
for fail in [None,('p',2),('r',1)]:
    print(fail,{name:compare(keys,fail) for name,keys in requests.items()})
for file in ['first.json','second.json','joint.json']:
    report=json.loads(Path(__file__).with_name(file).read_text())
    records=[o for name in ['clean','repair'] for k,o in report[name]['observations'].items() if k!='batch']
    print(file,[(arm,sum(r['planner'][arm]['queries'] for r in records),sum(r['planner'][arm]['returned_edges'] for r in records)) for arm in ['pairwise','round1']])
    sides=report['repair']['evidence']['raw']['dup']['conflicts'][0]['sides']
    assert [s['delta_id'] for s in sides]==sorted(s['delta_id'] for s in sides)
    if file=='first.json':
        control=report
    else:
        for name in ['clean','repair']:
            for current in (control,report):
                if name=='repair':
                    current[name]['observations']['dup']['conflicts'][0]['sides'].sort(key=lambda s:s['delta_id'])
            assert report[name]['observations']==control[name]['observations']
