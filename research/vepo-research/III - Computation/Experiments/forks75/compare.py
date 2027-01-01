import json
from pathlib import Path
root=Path(__file__).parent
def trial(k):
    raw=json.loads((root/f'payload{k}.json').read_text())
    setup=json.loads((root/f'payload{k}.setup').read_text())
    trace=json.loads((root/f'payload{k}.ledger').read_text())
    pins=setup['pins']
    assert len(trace)==81 and len(setup['compiler'])==7
    assert [r['request']['id'] for r in trace if r['response']['result'].get('isError')]==[72]
    edges={e['pin']:e for e in setup['edges']}
    assert len(edges)==32
    for i,e in enumerate(edges.values()):
        if i:
            p=edges[pins[i&(i-1)]]
            assert e['parent']==p['pin'] and p['after']==e['before']
            assert e['state']==p['state']+e['sign']*(2 if e['index']<6 else 1)
    out={}
    n=cold=warm=0
    for tag,r in raw.items():
        a=r['adapter']
        assert a['report']==r['warm']['report']==r['cold']['report']
        cold+=r['cold']['parses']
        warm+=r['warm']['parses']
        for e,t in zip(a['events'],a['report']['results'],strict=True):
            n+=1
            assert e['pin']==t['delta_id']
            t['delta_id']=pins.index(e['pin'])
            if 'edge' in e:assert e['edge']==edges[e['pin']]
            else:assert e['reject']
        out[tag]=a['report']
    print(k,n,cold,warm,len(json.dumps(list(edges.values()),separators=(',',':')).encode()),len({e['state'] for e in edges.values()}))
    return out,setup['compiler'],setup['table']
assert trial(1)==trial(2)
