import json
from pathlib import Path
from collections import Counter
def audit(p):
    rows=json.loads(p.read_text())
    result=[]
    extra={}
    for t,r in enumerate(rows):
        expected=[a['report'] for a in r['expected']]
        for m,a in r['actual'].items():
            assert a['reports']==expected
            assert sum(len(e['paths']) for e in a['log'])==a['sent']
            result.append((r['mask'],m,a['calls'],a['sent'],a['attempts'],a['parses']))
        if t>=64:continue
        for m in ['single','fixed','all']:
            groups={'single':[[i] for i in range(7)],'fixed':[list(range(3)),list(range(3,7))],'all':[list(range(7))]}[m]
            calls=sent=tried=0
            for group in groups:
                certain=set()
                while group:
                    group.sort(key=certain.__contains__)
                    calls+=1
                    sent+=len(group)
                    for i,x in enumerate(group):
                        tried+=1
                        if r['mask']>>x&1:
                            certain.update(group[:i])
                            group.pop(i)
                            break
                    else:group=[]
            assert (calls,sent)==tuple(r['actual'][m][k] for k in ('calls','sent'))
            extra.setdefault(m,[]).append(tried)
    print(p.name,{m:(sum(v),max(v)) for m,v in extra.items()})
    return result
base=Path(__file__).parent
assert audit(base/'payload1.json')==audit(base/'payload2.json')
