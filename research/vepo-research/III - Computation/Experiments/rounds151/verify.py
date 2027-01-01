from pathlib import Path
from collections import Counter
import json,sys
def audit(p):
    cases=json.loads(Path(p).read_bytes())['trace']
    print('cases',len(cases))
    for m in ('1','2','3','4','6','implicit'):
        arr=[z['result'][m] for z in cases]
        print(m,Counter(x['positions'] for x in arr),[x['positions'] for x in arr[:7]],'all-path total',sum(x['positions'] for x in arr[22:86]))
        assert all(z['reports']==[e['report'] for e in c['observed']] for z,c in zip(arr,cases))
        if m!='implicit':
            assert all(len(x['rounds'])<=int(m) for x in arr)
            assert all(['/'.join(['ab'[k] for k in row]+['leaf.go']) for group in x['rounds'] for row in group]==[e['path'] for e in x['tape']] for x in arr)
            print('max',max(x['positions'] for x in arr),'max rounds',max(len(x['rounds']) for x in arr))
        if m=='implicit':
            assert all(x['positions']==7 for x in arr[22:86])
            print('terminal witnesses',len({next(q['path'] for q in x['tape'] if q['answer']['report']['results'][0]['status']!='unavailable') for x in arr[22:86]}))
        print('materialized canonical reports',sum(len(json.dumps(r,sort_keys=True,separators=(',',':')).encode())+1 for z in arr for r in z['reports']))
    pin=Path(p).with_name('test'+Path(p).stem[-1]+'.txt').read_text().split('pin base tree blob dig ')[1].split()[0]
    def normalize(a):
        if type(a)==dict:
            if 'delta_id' in a:
                assert a['delta_id']==pin
                a['delta_id']='PIN'
            for x in a.values():normalize(x)
        if type(a)==list:
            for x in a:normalize(x)
    normalize(cases)
    return cases
assert audit(sys.argv[1])==audit(sys.argv[2])
print('trace identity up to sole guarded pin field')
