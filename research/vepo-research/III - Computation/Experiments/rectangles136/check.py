import json,sys
from pathlib import Path
def check(fn):
    t=json.loads(Path(fn).read_text())['trace']
    for idx in (range(16),range(16,25),range(27,43),[0],[15],[36],[43],[48]):
        print('group',idx)
        for m in t[0]['result']:
            z=[t[i]['result'][m] for i in idx]
            print(m,*(sum(r[k] for r in z) for k in ['probes','attempts','calls','tx','rx','late']))
    return [[(m,[(q['rows'],q['cols']) for q in v['tape']]) for m,v in event['result'].items()] for event in t]
assert check(sys.argv[1])==check(sys.argv[2])
print('cost identities checked in run.py and tapes equal')
