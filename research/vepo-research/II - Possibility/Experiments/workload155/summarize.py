import json
from pathlib import Path
from collections import Counter
d=json.loads(Path(__file__).with_name('weighted.json').read_bytes())
for mode in ['client','log']:
    result=Counter()
    by=Counter()
    for key,v in d.items():
        if not key.endswith(mode):continue
        t=key.split('-')[0]
        base=v['baseline']
        held=v['held']
        exact=v.get('exact')
        r=v.get('solver',{})
        result['all']+=1
        result['ins<held']+=base<held
        result['ins>held']+=base>held
        result['moves']+=sum(x['moves'] for x in v['starts'])
        result['terms']+=sum(x['terms'] for x in v['starts'])
        by.update(x['end'] for x in v['starts'])
        if exact:
            result['cert']+=1
            result['cert<held']+=exact<held
            result['cert<ins']+=exact<base
            result['peak<held']+=exact[0]<held[0]
            result['peak<ins']+=exact[0]<base[0]
        else:
            print('open',key,r.get('lower'),r.get('upper'),r.get('prior',{}).get('attempts'),v.get('error'))
        if (exact and exact<base) or base>held:print('contrast',key,held,base,exact)
    print(mode,result,by)
