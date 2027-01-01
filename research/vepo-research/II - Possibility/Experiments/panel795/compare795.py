from pathlib import Path
import json
from collections import Counter
home=Path(__file__).parent
def logs(k):
    return [json.loads(l) for l in (home/(k+'.log')).read_text().splitlines()]
a,b=logs('old'),logs('new')
assert len(a)==len(b)==26
common=Counter()
sums=[Counter(),Counter()]
improve=Counter()
same=Counter()
unknown=Counter()
covered=0
def compute(obj):
    core=obj['compiler']
    c=obj.get('arithmetic',core)
    g=obj['reverse']
    o=Counter(pairs=c.get('pairs',0),sums=c.get('sums',0),coeff=c.get('coefficients',0),
              splits=g.get('block',0),updates=g.get('updates',0),states=g.get('outside',0),
              mask=g.get('edge',0),fan=g.get('fan',0),terms=c.get('terms',0),join=c.get('join',0))
    o['combined']=o['pairs']+o['splits']
    return o
for x,y in zip(a,b):
    assert all(x[k]==y[k] for k in ('name','d','delay'))
    name=x['name']
    if 'compiler' in x and 'compiler' in y:
        for k,t in y['compiler'].items():
            assert t==x['compiler'][k],(name,k,t,x['compiler'][k])
    if 'unknown' in x or 'unknown' in y:
        print('unknown',name,x.get('unknown'),y.get('unknown'))
        unknown['old']+=int('unknown' in x)
        unknown['new']+=int('unknown' in y)
        continue
    assert x['counts']==y['counts']
    covered+=1
    common.update(y['compiler'])
    p,q=compute(x),compute(y)
    for k in p:
        improve[k]+=int(p[k]>q[k])
        same[k]+=int(p[k]==q[k])
    sums[0].update(p)
    sums[1].update(q)
    print(name,x['d'],p['pairs'],q['pairs'],p['splits'],q['splits'],p['updates'],q['updates'],round(q['combined']/max(1,p['combined']),5))
print('coverage',covered,dict(unknown))
print('shared',dict(common))
print('old',dict(sums[0]))
print('new',dict(sums[1]))
print('lower',dict(improve))
print('same',dict(same))
