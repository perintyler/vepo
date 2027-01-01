import json
from pathlib import Path
from collections import Counter
tot=Counter()
for l in (Path(__file__).parent/'main.log').read_text().splitlines():
    r=json.loads(l)
    print(r['key'],r['files'],r['stage'],r.get('error'))
    for t in r.get('results',[]):
        print(t['donor'],t['stage'],t.get('variables'),t.get('labels'),t.get('population'),t.get('d'),len(t.get('front',[])),t.get('selected'),t.get('novel'),t.get('error'),{k:v for k,v in t.items() if k.endswith('_limit')})
        if 'front' not in t:continue
        w=Counter(t['fast'])
        q=Counter(t['query'])
        s=Counter(t['baseline'])
        tot.update(dict(done=1,verified=t['stage']=='verified',novel=t.get('novel',0),billions=t['population']>=10**9,tradeoff=len(t['front'])>1,miss=len(t['unsupported']),fast=sum(w[j] for j in ['walk','corners','tie','fallback']),full=t['full'].get('pairs',0),base=s['pairs'],probe=q['pairs'],nodes=q['nodescan'],powers=q['term'],group=q['extend'],degrees=q['degrees'],baseextend=s['extend']+s['group']))
print(dict(tot))
