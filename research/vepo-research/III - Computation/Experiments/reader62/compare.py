import json
from pathlib import Path
here=Path(__file__).parent
def normalized(path):
    def rep(x):
        if isinstance(x,list):return list(map(rep,x))
        if not isinstance(x,dict):return x
        return {k:pins.setdefault(v,len(pins)) if k=='delta_id' else rep(v) for k,v in x.items()}
    pins={}
    raw=json.loads(path.read_text())
    for tag,trial in raw.items():
        assert trial['adapter']['report']==trial['warm']['report']==trial['cold']['report']
    out={k:rep(v['adapter']['report']) for k,v in raw.items()}
    assert len(pins)==18
    return out
for i in (1,2):
    records=json.loads((here/f'payload{i}.ledger').read_text())
    assert [r['request']['id'] for r in records]==list(range(1,48))
    assert [r['response']['id'] for r in records if r['response']['result'].get('isError')]==[39]
    for r in records[1:]:
        if r['request']['id']==39:continue
        assert r['response']['result']['structuredContent']['delta_id']==r['request']['params']['arguments']['delta']
assert all(normalized(here/'payload1.json')==normalized(folder/f'payload{i}.json') for i in (1,2) for folder in (here,here.parent/'bind61'))
print('reports match in all four runs. Reader failure at request 39 twice.')
