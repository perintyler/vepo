from pathlib import Path
from collections import Counter
import json
home=Path(__file__).parent
def load(k):
    rows=[json.loads(l) for l in (home/k).read_text().splitlines()]
    assert len(rows)==26
    return rows
def fields(x):
    a=x['arithmetic']
    b=x['reverse']
    return Counter(pairs=a.get('pairs',0),block=b.get('block',0),updates=b.get('updates',0),
      slots=a.get('coefficients',0),states=b.get('outside',0),choose=a.get('choose',0),grouped=a.get('grouped',0),classify=a.get('classify',0),broadcast=b.get('broadcast',0),power_terms=b.get('power_terms',0),total=a.get('pairs',0)+b.get('block',0))
s,t,win,tie=Counter(),Counter(),Counter(),Counter()
for x,y in zip(load('../panel795/new.log'),load('new.log')):
    assert x['name']==y['name'] and x['d']==y['d']
    if y.get('unknown'):
        print('unknown',y['name'],y['unknown'])
        continue
    assert x['counts']==y['counts'] and x['compiler']==y['compiler']
    a,b=fields(x),fields(y)
    for k in a:
        win[k]+=int(a[k]>b[k])
        tie[k]+=int(a[k]==b[k])
    s.update(a)
    t.update(b)
    print(x['name'],a['total'],b['total'],round(b['total']/max(a['total'],1),4),b['grouped'])
print(dict(s),dict(t),dict(win),dict(tie))
