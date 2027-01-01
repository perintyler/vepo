from pathlib import Path
import json,sys
def read(fn):
    trace=json.loads(Path(fn).read_text())['trace']
    sizes=lambda x:1+len(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
    for m in trace[0]['result']:
        costs=[(r['result'][m]['probes'],r['result'][m]['calls']) for r in trace]
        print(m,'healthy',costs[0],'missing',costs[15],'exhaustive',tuple(map(sum,zip(*costs[:16]))),'normalized bytes',sum(sizes(z['answer']) for r in trace for z in r['result'][m]['tape']))
    for t in range(27,43,2):
        j=(t-27)//2%4
        v=trace[t]['observed'][j]['report']['results']
        assert len(set(o['error'] for o in v))==1
        v=trace[t+1]['observed'][j]['report']['results']
        assert sum('CAS error' in o.get('error','') for o in v)==1
    assert all('CAS error' in o['error'] for path in trace[43]['observed'][:4] for o in path['report']['results'])
    return [[[(q['rows'],q['path']) for q in r['result'][m]['tape']] for m in sorted(r['result'])] for r in trace]
assert read(sys.argv[1])==read(sys.argv[2])
print('matched tapes and priority')
