from pathlib import Path
from collections import Counter
import json,sys
def audit(p):
    cases=json.loads(Path(p).read_bytes())['trace']
    print('cases',len(cases))
    for m in ('lex','implicit'):
        arr=[z['result'][m] for z in cases]
        print(m,Counter(x['positions'] for x in arr),[x['positions'] for x in arr[:7]],'all-path total',sum(x['positions'] for x in arr[22:86]))
        assert all(z['reports']==[e['report'] for e in c['observed']] for z,c in zip(arr,cases))
        if m=='implicit':
            assert all(x['positions']==7 for x in arr[22:86])
            print('terminal witnesses',len({next(q['path'] for q in x['tape'] if q['answer']['report']['results'][0]['status']!='unavailable') for x in arr[22:86]}))
        print('materialized canonical reports',sum(len(json.dumps(r,sort_keys=True,separators=(',',':')).encode())+1 for z in arr for r in z['reports']))
    return cases
assert audit(sys.argv[1])==audit(sys.argv[2])
print('exact trace identity')
