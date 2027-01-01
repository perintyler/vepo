import json,sys,collections
from pathlib import Path
def inspect(fn):
    t=json.loads(Path(fn).read_text())['trace']
    count=collections.Counter()
    for event in t:
        for j,vec in enumerate(event['observed'][:6]):
            active=[v for i,v in enumerate(vec['report']['results']) if event['active']>>i&1]
            errs=collections.Counter(v.get('error') for v in active if v['status']=='unavailable')
            if j in event['missing']:
                count[len(active),sum(errs.values()),len(errs)]+=1
            else:assert not errs
    print(count)
    for y in t[:3]+t[16:17]:
        print(y['active'],y['missing'],[(m,r['calls'],r['probes']) for m,r in y['result'].items()])
    return [(y['active'],y['missing'],[(m,[(z['path'],z['idx']) for z in r['tape']]) for m,r in y['result'].items()]) for y in t]
a,b=map(inspect,sys.argv[1:])
assert a==b
print('schedules identical')
