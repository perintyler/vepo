from pathlib import Path
import json
base=Path(__file__).parent
def audit(passid):
    rows=json.loads((base/f'payload{passid}.json').read_text())['trace']
    result=[]
    for key in ('plan','lru','first','single'):
        bad=0
        misses=[]
        for t,e in enumerate(rows):
            z=e[key]
            assert z['report']==e['cold']['report']==e['hot']['report']
            assert e['lost']==(z['report']['results'][0]['status']=='unavailable')
            if z['slot']!=None:assert ('read_failure' in z['events'][0])==e['lost']
            if z['events'][0].get('native',{}).get('parses',0):
                assert not e['lost']
                misses.append((t,e['x']))
            result.append((t,e['x'],e['lost'],z['slot'],z['before'],z['after'],z['paid'],z['bound'],z['cost']))
        assert len(misses)==len(set(i for t,i in misses))==z['cost']['fallback_parses']
        print(passid,key,misses)
    return result
assert audit(2)==audit(3)
