from pathlib import Path
from collections import Counter
import json
E=Path(__file__).parent
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
total=Counter()
for r in rows:
    print(r['key'],len(r['allnew']))
    total['extra']+=len(r['allnew'])
    total.update({k:r['baseline'][k] for k in ('yes','no','other','cfg_attr','items')})
    for name in ['--unix','--nonunix']:
        s=r[name]
        print(name,s['laws'],s['lost'],s['graph'],s['bare'],len(s['extra']),len(s['failures']),s.get('mount'))
        total[name+' rows']+=len(s['extra'])
        total[name+' lost']+=s['lost']
        total[name+' counter']+=len(s['failures'])
        for kind in ['base','co']:
            for tag in ['size','old']:
                x=s[kind+tag]
                key=kind+' '+name
                total[key+' visits']+=len(x['visits'])
                total[key+' violating']+=sum(sum(v)>0 for v in x['visits'])
                total[key+' midviolations']+=sum(x['middle'])
                total[key+' badmids']+=int(sum(x['middle'])>0)
print(total)
assert len(rows)==7
